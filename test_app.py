import os,tempfile,unittest,re
temp=tempfile.TemporaryDirectory()
os.environ.update(DATA_DIR=temp.name,ADMIN_PASSWORD='test-password-only')
from app import app

class WeddingTest(unittest.TestCase):
    def test_privacy(self):
        host,guest=app.test_client(),app.test_client()
        def post(client,url,**kwargs):
            client.get(url)
            with client.session_transaction() as s: kwargs['csrf']=s['csrf']
            return client.post(url,data=kwargs,follow_redirects=True)
        post(host,'/admin',action='login',password='test-password-only')
        page=post(host,'/admin',action='add',names='Alice\nBob')
        a,b=re.findall(r'value="(/i/[\w-]+)',page.text)
        self.assertNotIn('Bob',guest.get(a).text)
        self.assertEqual(guest.post(a,data={'reply':'Coming'}).status_code,403)
        post(guest,a,reply='Coming',fullname='Alice',plus='yes',companion='Riley',food='private note',music2='Sway')
        self.assertNotIn('private note',guest.get(b).text)
        self.assertNotIn('Alice',guest.get('/admin').text)
        self.assertEqual(post(guest,'/admin',action='add',names='C').status_code,403)
        page=post(host,'/admin',action='gift',guest=a[3:],item='Honeymoon',amount='45.20')
        for text in ('Riley','Sway','2 attending','private note','Coming · 1','$45.20'): self.assertIn(text,page.text)
        self.assertNotIn('Honeymoon',guest.get(a).text)
        post(guest,a,reply='Declined')
        self.assertIn('Declined · 1',host.get('/admin').text)
        post(host,'/admin',action='rotate',guest=a[3:])
        self.assertEqual(guest.get(a).status_code,404)
        self.assertIn('$45.20',host.get('/admin').text)
    def test_public_rsvp(self):
        host,guest=app.test_client(),app.test_client()
        guest.get('/')
        with guest.session_transaction() as s: token=s['csrf']
        self.assertEqual(guest.post('/',data={'csrf':token,'reply':'Coming','fullname':''}).status_code,400)
        guest.post('/',data={'csrf':token,'reply':'Coming','fullname':'Nora Public','plus':'no','food':'None','music':'Golden'})
        self.assertIn('celebrate with you',guest.get('/').text)
        host.get('/admin')
        with host.session_transaction() as s: t2=s['csrf']
        page=host.post('/admin',data={'csrf':t2,'action':'login','password':'test-password-only'},follow_redirects=True)
        self.assertIn('Nora Public',page.text)
        self.assertIn('sarzmnd.pythonanywhere.com',page.text)
        self.assertNotIn('Nora Public',guest.get('/').text)
if __name__=='__main__': unittest.main()
