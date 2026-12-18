import os, secrets, sqlite3, getpass, time
from pathlib import Path
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from flask import Flask, request, session, abort, redirect, render_template, g, flash
from werkzeug.security import generate_password_hash, check_password_hash
import invitation as info

app = Flask(__name__)
root = Path(__file__).parent.resolve()
data = Path(os.getenv('DATA_DIR', root/'private'))
data.mkdir(exist_ok=True, parents=True)
app.config.update(SECRET_KEY=secrets.token_hex(32), MAX_CONTENT_LENGTH=16384,
    SESSION_COOKIE_SECURE=os.getenv('HTTPS')=='1', SESSION_COOKIE_SAMESITE='Lax',
    PERMANENT_SESSION_LIFETIME=timedelta(hours=4))
if __name__=='__main__' and not os.getenv('ADMIN_PASSWORD'):
    os.environ['ADMIN_PASSWORD']=getpass.getpass('Choose your private dashboard password (12+ characters): ')
password=os.getenv('ADMIN_PASSWORD','')
if len(password)<12:
    raise RuntimeError('Set ADMIN_PASSWORD to at least 12 characters')
hashed=generate_password_hash(password)
del password
dbfile=data/'wedding.db'
with sqlite3.connect(dbfile) as con:
    con.executescript("""
    CREATE TABLE IF NOT EXISTS guests(token TEXT PRIMARY KEY,name TEXT,status TEXT DEFAULT 'Pending',note TEXT DEFAULT '',updated TEXT);
    CREATE TABLE IF NOT EXISTS gifts(id INTEGER PRIMARY KEY,token TEXT REFERENCES guests(token),item TEXT,cents INTEGER);
    """)
    existing={row[1] for row in con.execute('PRAGMA table_info(guests)')}
    for field in ('fullname','companion','food','food2','music','music2'):
        if field not in existing:
            con.execute(f"ALTER TABLE guests ADD COLUMN {field} TEXT DEFAULT ''")
con.close()

@app.before_request
def prepare():
    session.setdefault('csrf',secrets.token_urlsafe())
    if request.method=='POST' and request.form.get('csrf')!=session['csrf']:
        abort(403)
    g.db=sqlite3.connect(dbfile)
    g.db.row_factory=sqlite3.Row
    g.db.execute('PRAGMA foreign_keys=ON')

@app.teardown_request
def close(error):
    if 'db' in g: g.db.close()

@app.after_request
def privacy(r):
    r.headers.update({'Cache-Control':'no-store','Referrer-Policy':'no-referrer',
      'X-Frame-Options':'DENY','X-Robots-Tag':'noindex, nofollow','X-Content-Type-Options':'nosniff',
      'Content-Security-Policy':"default-src 'self'; style-src 'self' 'unsafe-inline'; base-uri 'none'; form-action 'self'"})
    return r

@app.route('/',methods=['GET','POST'])
@app.route('/i/<token>',methods=['GET','POST'])
def home(token=None):
    guest=None
    if token:
        guest=g.db.execute('SELECT * FROM guests WHERE token=?',(token,)).fetchone()
        if not guest: abort(404)
    if request.method=='POST':
        reply=request.form.get('reply')
        if reply not in ('Coming','Declined'): abort(400)
        if not token:
            # Public link: each reply becomes a new guest entry on the dashboard
            if request.form.get('website'): abort(400)
            invited=request.form.get('fullname','').strip()[:100]
            if not invited: abort(400)
            token=secrets.token_urlsafe(24)
            g.db.execute('INSERT INTO guests(token,name) VALUES(?,?)',(token,invited))
            session['thanks']=reply
        def answer(key):
            return request.form.get(key,'').strip()[:300] if reply=='Coming' else ''
        name=answer('fullname')
        pair=answer('plus')=='yes'
        companion=answer('companion') if pair else ''
        if reply=='Coming' and (not name or answer('plus') not in ('yes','no') or (pair and not companion)):
            abort(400)
        g.db.execute('''UPDATE guests SET status=?,fullname=?,companion=?,food=?,food2=?,
            music=?,music2=?,updated=CURRENT_TIMESTAMP WHERE token=?''',
            (reply,name,companion,answer('food'),answer('food2') if pair else '',
             answer('music'),answer('music2') if pair else '',token))
        g.db.commit()
        return redirect(request.path+'#rsvp')
    v=int(max((root/'static'/f).stat().st_mtime for f in ('wedding.css','wedding.js')))
    return render_template('invite.html',w=info,v=v,day=date.fromisoformat(info.date),guest=guest,r=info.rsvp,
        thanks=session.pop('thanks',None) if not token else None,
        photos=sorted(p.name for p in (root/'static/photos').glob('*') if p.suffix.lower() in ['.jpg','.jpeg','.webp','.png']))

@app.route('/admin',methods=['GET','POST'])
def admin():
    if request.method=='POST':
        f=request.form
        action=f.get('action')
        if action=='login':
            if not check_password_hash(hashed,f.get('password','')):
                time.sleep(1)
                flash('Incorrect password.')
            else:
                session.clear()
                session.permanent=True
                session['owner']=True
        elif not session.get('owner'): abort(403)
        elif action=='logout': session.clear()
        elif action=='add':
            for name in f.get('names','').splitlines():
                if name.strip():
                    g.db.execute('INSERT INTO guests(token,name) VALUES(?,?)',(secrets.token_urlsafe(24),name.strip()[:100]))
        elif action=='gift':
            try:
                amount=Decimal(f['amount'] or '0')
                if not 0<=amount<=10000000 or amount!=amount.quantize(Decimal('.01')): abort(400)
                if not f['item'].strip(): abort(400)
                g.db.execute('INSERT INTO gifts(token,item,cents) VALUES(?,?,?)',(f['guest'],f['item'].strip()[:150],int(amount*100)))
            except (InvalidOperation,sqlite3.IntegrityError): abort(400)
        elif action=='remove':
            g.db.execute('DELETE FROM gifts WHERE id=?',(f['id'],))
        elif action=='rotate':
            g.db.execute('BEGIN')
            g.db.execute('PRAGMA defer_foreign_keys=ON')
            new=secrets.token_urlsafe(24)
            for table in ('guests','gifts'):
                g.db.execute(f'UPDATE {table} SET token=? WHERE token=?',(new,f['guest']))
        else: abort(400)
        g.db.commit()
        return redirect('/admin')
    if not session.get('owner'): return render_template('admin.html')
    guests=g.db.execute('SELECT * FROM guests ORDER BY name COLLATE NOCASE').fetchall()
    gifts=g.db.execute('SELECT * FROM gifts JOIN guests USING(token) ORDER BY id DESC').fetchall()
    counts={s:sum(p['status']==s for p in guests) for s in ('Coming','Declined','Pending')}
    return render_template('admin.html',share=info.share_message+' '+info.site_url,people=guests,gifts=gifts,counts=counts,
        donors=len(set(x['token'] for x in gifts)),total=sum(x['cents'] for x in gifts)/100)

if __name__=='__main__':
    from waitress import serve
    print('Invitation http://127.0.0.1:8080/    Dashboard http://127.0.0.1:8080/admin')
    serve(app,host=os.getenv('HOST','127.0.0.1'),port=int(os.getenv('PORT','8080')))
