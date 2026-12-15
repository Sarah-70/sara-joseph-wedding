"""
Sara & Joseph wedding app (Flask).

Guest site:   /          cover, venue, attire, timeline, RSVP, registry
Your pages:   /admin     private dashboard with charts (password protected)

Run locally:  python app.py   then open http://127.0.0.1:5000
"""
import csv
import hmac
import io
import os
import re
import secrets
import sqlite3
from datetime import date, datetime, timedelta
from functools import wraps

from flask import (Flask, Response, abort, flash, g, jsonify, redirect,
                   render_template, request, session, url_for)
from markupsafe import Markup, escape
from werkzeug.utils import secure_filename

import charts
import config

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.environ.get("DB_PATH", os.path.join(DATA_DIR, "wedding.db"))
GUEST_LIST_PATH = os.environ.get("GUEST_LIST_PATH", os.path.join(DATA_DIR, "guest_list.csv"))
PHOTO_DIR = os.path.join(BASE_DIR, "static", "photos")
PHOTO_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

app = Flask(__name__)
app.config.update(
    SECRET_KEY=config.SECRET_KEY,
    MAX_CONTENT_LENGTH=40 * 1024 * 1024,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(days=30),
)

# One row per invitation reply. Replying again with the same name updates the row.
RSVP_COLUMNS = {
    "name_key": "TEXT UNIQUE NOT NULL",
    "name": "TEXT NOT NULL",
    "attending": "INTEGER NOT NULL",
    "plus_one": "INTEGER NOT NULL DEFAULT 0",
    "plus_one_name": "TEXT",
    "dietary": "TEXT",
    "plus_one_dietary": "TEXT",
    "music": "TEXT",
    "plus_one_music": "TEXT",
    "message": "TEXT",
    "created_at": "TEXT NOT NULL",
    "updated_at": "TEXT NOT NULL",
}
SCHEMA = (
    "CREATE TABLE IF NOT EXISTS rsvps (id INTEGER PRIMARY KEY AUTOINCREMENT, "
    + ", ".join(f"{k} {v}" for k, v in RSVP_COLUMNS.items()) + ");"
    """
    CREATE TABLE IF NOT EXISTS contributions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_id TEXT NOT NULL,
        name TEXT NOT NULL,
        email TEXT,
        amount REAL NOT NULL DEFAULT 0,
        method TEXT,
        message TEXT,
        verified INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );
    """
)


# ---------------------------------------------------------------------------
# Database helpers
# ---------------------------------------------------------------------------
def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    os.makedirs(PHOTO_DIR, exist_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.executescript(SCHEMA)
        # Add any new columns to a database made by an older version of this app
        have = {r[1] for r in con.execute("PRAGMA table_info(rsvps)")}
        for col, typ in RSVP_COLUMNS.items():
            if col not in have:
                typ = typ.replace(" UNIQUE", "").replace(" NOT NULL", "")
                con.execute(f"ALTER TABLE rsvps ADD COLUMN {col} {typ}")


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def now_iso():
    return datetime.now().isoformat(timespec="seconds")


def name_key(text):
    """Loose match key: lowercase letters/digits only (works for any alphabet)."""
    return re.sub(r"[\W_]+", "", (text or "").casefold())


def clean(text, limit):
    return (text or "").strip()[:limit]


def list_photos():
    if not os.path.isdir(PHOTO_DIR):
        return []
    return sorted(f for f in os.listdir(PHOTO_DIR)
                  if os.path.splitext(f)[1].lower() in PHOTO_EXT and not f.startswith("."))


def registry_titles():
    return {r["id"]: r["label"] for r in config.REGISTRY_LINKS}


def registry_totals(verified_only=None):
    sql = "SELECT item_id, SUM(amount) AS total FROM contributions"
    if verified_only is True:
        sql += " WHERE verified = 1"
    elif verified_only is False:
        sql += " WHERE verified = 0"
    sql += " GROUP BY item_id"
    return {r["item_id"]: r["total"] or 0 for r in get_db().execute(sql)}


def rsvp_is_open():
    if not config.RSVP_DEADLINE:
        return True
    return date.today() <= date.fromisoformat(config.RSVP_DEADLINE)


def load_guest_list():
    """Optional data/guest_list.csv with columns: name, household, invited_count, email."""
    if not os.path.exists(GUEST_LIST_PATH):
        return []
    out = []
    with open(GUEST_LIST_PATH, newline="", encoding="utf-8-sig") as fh:
        for row in csv.DictReader(fh):
            row = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            if not row.get("name"):
                continue
            try:
                count = int(row.get("invited_count") or 1)
            except ValueError:
                count = 1
            out.append({"name": row["name"], "household": row.get("household", ""),
                        "invited_count": count, "email": row.get("email", "")})
    return out


@app.template_filter("ampm")
def ampm_filter(text):
    """Show AM/PM in small capitals, like the printed card."""
    return Markup(re.sub(r"\b(AM|PM)\b", r'<span class="sc">\1</span>', str(escape(text))))


@app.template_filter("fill")
def fill_filter(text):
    """Replace {deadline} in RSVP wording."""
    return str(text).replace("{deadline}", config.RSVP_DEADLINE_TEXT or "")


# ---------------------------------------------------------------------------
# Security: CSRF token, guest access code, admin login
# ---------------------------------------------------------------------------
def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


@app.before_request
def check_csrf():
    if request.method == "POST":
        sent = request.form.get("_csrf", "")
        if not sent or not hmac.compare_digest(sent, session.get("_csrf", "")):
            abort(400, "Your session expired. Please refresh the page and try again.")


def guest_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if config.GUEST_ACCESS_CODE and not (session.get("guest_ok") or session.get("admin")):
            if request.method == "POST":
                abort(403)
            return redirect(url_for("enter"))
        return view(*args, **kwargs)
    return wrapper


def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("admin"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapper


@app.context_processor
def inject_globals():
    return {"cfg": config, "csrf_token": csrf_token}


@app.after_request
def security_headers(resp):
    resp.headers.setdefault("X-Content-Type-Options", "nosniff")
    resp.headers.setdefault("Referrer-Policy", "same-origin")
    if request.path.startswith("/admin"):
        resp.headers["Cache-Control"] = "no-store"
        resp.headers["X-Robots-Tag"] = "noindex"
    return resp


# ---------------------------------------------------------------------------
# Guest pages
# ---------------------------------------------------------------------------
@app.route("/enter", methods=["GET", "POST"])
def enter():
    if not config.GUEST_ACCESS_CODE:
        return redirect(url_for("index"))
    if request.method == "POST":
        code = request.form.get("code", "").strip().casefold()
        if hmac.compare_digest(code.encode(), config.GUEST_ACCESS_CODE.strip().casefold().encode()):
            session["guest_ok"] = True
            session.permanent = True
            return redirect(url_for("index"))
        flash("That code doesn't match. It's printed on your invitation.")
    return render_template("enter.html")


@app.route("/")
@guest_required
def index():
    return render_template("index.html", photos=list_photos(), rsvp_open=rsvp_is_open(),
                           illustrated_timeline=len(config.TIMELINE) == 5)


@app.post("/rsvp")
@guest_required
def rsvp():
    f = request.form
    if f.get("website"):                      # spam bot honeypot
        return jsonify(ok=True)
    if not rsvp_is_open():
        return jsonify(ok=False, error=config.RSVP_TEXT["closed"]), 400

    name = clean(f.get("name"), 100)
    attending = f.get("attending")
    if not name or attending not in ("yes", "no"):
        return jsonify(ok=False, error=config.RSVP_TEXT["name_required"]), 400

    coming = attending == "yes"
    plus_one = coming and config.ALLOW_PLUS_ONE and f.get("plus_one") == "yes"
    plus_name = clean(f.get("plus_one_name"), 100) if plus_one else ""
    if plus_one and not plus_name:
        plus_name = f"Guest of {name}"

    ts = now_iso()
    db = get_db()
    db.execute(
        """INSERT INTO rsvps (name_key, name, attending, plus_one, plus_one_name, dietary,
                              plus_one_dietary, music, plus_one_music, message, created_at, updated_at)
           VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
           ON CONFLICT(name_key) DO UPDATE SET
             name=excluded.name, attending=excluded.attending, plus_one=excluded.plus_one,
             plus_one_name=excluded.plus_one_name, dietary=excluded.dietary,
             plus_one_dietary=excluded.plus_one_dietary, music=excluded.music,
             plus_one_music=excluded.plus_one_music, message=excluded.message,
             updated_at=excluded.updated_at""",
        (name_key(name), name, int(coming), int(plus_one), plus_name,
         clean(f.get("dietary"), 300) if coming else "",
         clean(f.get("plus_one_dietary"), 300) if plus_one else "",
         clean(f.get("music"), 150) if coming else "",
         clean(f.get("plus_one_music"), 150) if plus_one else "",
         clean(f.get("message"), 1000), ts, ts),
    )
    db.commit()
    return jsonify(ok=True)


@app.post("/gift")
@guest_required
def gift():
    f = request.form
    if f.get("website"):
        return jsonify(ok=True)
    item_id = f.get("item_id", "")
    name = clean(f.get("name"), 100)
    raw = (f.get("amount") or "0").replace("$", "").replace(",", "").strip() or "0"
    try:
        amount = round(float(raw), 2)
    except ValueError:
        amount = -1
    if item_id not in registry_titles() or not name or not (0 <= amount <= 100000):
        return jsonify(ok=False, error="Please add your name and a valid amount."), 400
    db = get_db()
    db.execute(
        "INSERT INTO contributions (item_id, name, amount, method, message, created_at) "
        "VALUES (?,?,?,?,?,?)",
        (item_id, name, amount, registry_titles()[item_id], clean(f.get("message"), 1000), now_iso()),
    )
    db.commit()
    return jsonify(ok=True)


@app.route("/manifest.webmanifest")
def manifest():
    """Lets guests 'Add to Home Screen' so the site opens like an app."""
    c = config.COUPLE
    return jsonify({
        "name": f"{c['partner1']} & {c['partner2']}",
        "short_name": f"{c['partner1'][0]} & {c['partner2'][0]}",
        "start_url": "/",
        "display": "standalone",
        "background_color": config.THEME["background"],
        "theme_color": config.THEME["background"],
        "icons": [
            {"src": url_for("static", filename="icons/icon-192.png"), "sizes": "192x192", "type": "image/png"},
            {"src": url_for("static", filename="icons/icon-512.png"), "sizes": "512x512", "type": "image/png"},
        ],
    })


# ---------------------------------------------------------------------------
# Private admin area (only you)
# ---------------------------------------------------------------------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        pw = request.form.get("password", "")
        if hmac.compare_digest(pw.encode(), config.ADMIN_PASSWORD.encode()):
            session["admin"] = True
            session.permanent = True
            return redirect(url_for("admin"))
        flash("Wrong password.")
    return render_template("admin_login.html")


@app.post("/admin/logout")
def admin_logout():
    session.pop("admin", None)
    return redirect(url_for("index"))


def _rsvp_rows():
    return [dict(r) for r in get_db().execute("SELECT * FROM rsvps ORDER BY updated_at DESC")]


@app.route("/admin")
@admin_required
def admin():
    rsvps = _rsvp_rows()
    coming = [r for r in rsvps if r["attending"]]
    declined = [r for r in rsvps if not r["attending"]]

    # Who has not replied yet (needs data/guest_list.csv)
    invited = load_guest_list()
    replied = {r["name_key"] for r in rsvps} | {name_key(r["plus_one_name"]) for r in rsvps if r["plus_one_name"]}
    no_reply = [p for p in invited
                if name_key(p["name"]) not in replied
                and not (p["household"] and name_key(p["household"]) in replied)]

    n_guests = len(coming)
    n_plus = sum(1 for r in coming if r["plus_one"])
    pending_seats = sum(p["invited_count"] for p in no_reply)
    def has_need(v):
        return bool(v) and v.strip().casefold() not in {"none", "no", "n/a", "na", "nothing", "-"}
    dietary_count = (sum(1 for r in coming if has_need(r["dietary"]))
                     + sum(1 for r in coming if r["plus_one"] and has_need(r["plus_one_dietary"])))

    contributions = [dict(c) for c in get_db().execute(
        "SELECT * FROM contributions ORDER BY created_at DESC")]
    titles = registry_titles()
    for c in contributions:
        c["item_title"] = titles.get(c["item_id"], c["item_id"])
    received = registry_totals(verified_only=True)
    pledged = registry_totals(verified_only=False)

    chart_html = {
        "status": charts.rsvp_status(len(coming), len(declined), len(no_reply)),
        "headcount": charts.headcount(n_guests, n_plus, pending_seats),
        "timeline": charts.replies_over_time([(r["updated_at"], bool(r["attending"])) for r in rsvps]),
        "registry": charts.registry(config.REGISTRY_LINKS, received, pledged),
    }
    stats = {
        "headcount": n_guests + n_plus,
        "coming": len(coming),
        "plus_ones": n_plus,
        "declined": len(declined),
        "no_reply": len(no_reply) if invited else None,
        "dietary": dietary_count,
        "gift_total": sum(c["amount"] for c in contributions),
        "gift_received": sum(received.values()),
        "gift_count": len(contributions),
    }
    return render_template(
        "admin.html", stats=stats, charts=chart_html, plotly_tag=charts.plotly_script_tag(),
        coming=coming, declined=declined, no_reply=no_reply, has_guest_list=bool(invited),
        contributions=contributions, photos=list_photos(),
        weak_password=config.ADMIN_PASSWORD == "change-me",
    )


@app.post("/admin/rsvp/<int:rid>/delete")
@admin_required
def admin_delete_rsvp(rid):
    db = get_db()
    db.execute("DELETE FROM rsvps WHERE id = ?", (rid,))
    db.commit()
    return redirect(url_for("admin") + "#tables")


@app.post("/admin/gift/<int:cid>/toggle")
@admin_required
def admin_toggle_gift(cid):
    db = get_db()
    db.execute("UPDATE contributions SET verified = 1 - verified WHERE id = ?", (cid,))
    db.commit()
    return redirect(url_for("admin") + "#gifts")


@app.post("/admin/gift/<int:cid>/delete")
@admin_required
def admin_delete_gift(cid):
    db = get_db()
    db.execute("DELETE FROM contributions WHERE id = ?", (cid,))
    db.commit()
    return redirect(url_for("admin") + "#gifts")


@app.post("/admin/photos")
@admin_required
def admin_upload_photos():
    saved = 0
    for fh in request.files.getlist("photos"):
        fname = secure_filename(fh.filename or "")
        if not fname or os.path.splitext(fname)[1].lower() not in PHOTO_EXT:
            continue
        base, ext = os.path.splitext(fname)
        target, n = os.path.join(PHOTO_DIR, fname), 1
        while os.path.exists(target):
            target = os.path.join(PHOTO_DIR, f"{base}-{n}{ext}")
            n += 1
        fh.save(target)
        saved += 1
    flash(f"Uploaded {saved} photo(s).")
    return redirect(url_for("admin") + "#photos")


@app.post("/admin/photos/delete")
@admin_required
def admin_delete_photo():
    fname = secure_filename(request.form.get("filename", ""))
    path = os.path.join(PHOTO_DIR, fname)
    if fname and os.path.isfile(path):
        os.remove(path)
        flash(f"Removed {fname}.")
    return redirect(url_for("admin") + "#photos")


def _csv_response(filename, header, rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(header)
    w.writerows(rows)
    return Response("﻿" + buf.getvalue(), mimetype="text/csv",      # BOM so Excel reads accents
                    headers={"Content-Disposition": f"attachment; filename={filename}"})


@app.route("/admin/export/rsvps.csv")
@admin_required
def export_rsvps():
    rows = [[r["name"], "Yes" if r["attending"] else "No", "Yes" if r["plus_one"] else "No",
             r["plus_one_name"], r["dietary"], r["plus_one_dietary"], r["music"], r["plus_one_music"],
             r["message"], r["created_at"], r["updated_at"]] for r in _rsvp_rows()]
    return _csv_response("rsvps.csv", ["Name", "Coming", "Plus one", "Plus one name", "Dietary",
                                       "Plus one dietary", "Song", "Plus one song", "Note",
                                       "First reply", "Last update"], rows)


@app.route("/admin/export/gifts.csv")
@admin_required
def export_gifts():
    titles = registry_titles()
    rows = [[c["name"], titles.get(c["item_id"], c["item_id"]), c["amount"],
             "Yes" if c["verified"] else "No", c["message"], c["created_at"]]
            for c in get_db().execute("SELECT * FROM contributions ORDER BY created_at")]
    return _csv_response("gifts.csv", ["Name", "Where", "Amount", "Received", "Note", "Date"], rows)


init_db()

if __name__ == "__main__":
    # host 0.0.0.0 lets you open it on your phone on the same Wi-Fi: http://<your-computer-ip>:5000
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
