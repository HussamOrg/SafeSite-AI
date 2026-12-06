"""Isolated security regression: no cloud account, real credentials, or production data."""
import json
import tempfile
import unittest
from pathlib import Path
from starlette.testclient import TestClient
from starlette.applications import Starlette
from starlette.routing import Route
from starlette.responses import JSONResponse
from .security import AuthStore,CloudSecurity,COOKIE,password_hash,password_matches

PASSWORD='test-only-long-password-12345'
OTHER='test-only-different-password-67890'
ORIGIN='https://demo.example.test'
async def echo(request):return JSONResponse({'ok':True,'bytes':len(await request.body())})

class SecurityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.users={'owner':password_hash(PASSWORD),'professor':password_hash(OTHER)}
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='safesite-cloud-security-');self.clock=[1000.0]
        self.store=AuthStore(Path(self.tmp.name),self.users,lambda:self.clock[0])
        self.core=Starlette(routes=[Route('/',echo),Route('/api/private',echo,methods=['GET','POST']),Route('/api/images/id/original',echo),Route('/docs',echo),Route('/api/inspections/analyze',echo,methods=['POST'])])
        self.app=CloudSecurity(self.core,self.store,ORIGIN)
        self.client=TestClient(self.app,base_url=ORIGIN)
    def tearDown(self):self.client.close();self.tmp.cleanup()
    def login(self,user='owner',password=PASSWORD):
        return self.client.post('/auth/login',json={'username':user,'password':password},headers={'Origin':ORIGIN,'X-SafeSite-Login':'1'})
    def headers(self):return {'Origin':ORIGIN,'X-CSRF-Token':self.client.get('/auth/session').json()['csrf']}
    def test_unauthorized_api_image_docs_and_cookie_security(self):
        for url in ['/api/private','/api/images/id/original','/docs','/openapi.json']:
            r=self.client.get(url);self.assertEqual(r.status_code,401,url);self.assertEqual(r.headers['cache-control'],'no-store')
        self.assertEqual(self.client.get('/',follow_redirects=False).headers['location'],'/login')
        self.assertEqual(self.client.get('/healthz').status_code,200)
        self.assertEqual(self.client.get('/login',headers={'Sec-Fetch-Site':'cross-site','Sec-Fetch-Mode':'navigate','Sec-Fetch-Dest':'document'}).status_code,200)
        r=self.login();self.assertEqual(r.status_code,200)
        for attribute in ['HttpOnly','Secure','SameSite=strict','Path=/']:self.assertIn(attribute,r.headers['set-cookie'])
        self.assertNotIn('Domain=',r.headers['set-cookie'])
        self.assertEqual(self.client.get('/api/private').status_code,200)
    def test_csrf_origin_host_and_logout_revocation(self):
        self.login();token=self.client.cookies.get(COOKIE)
        self.assertEqual(self.client.post('/api/private',json={}).status_code,403)
        self.assertEqual(self.client.post('/api/private',json={},headers={**self.headers(),'Origin':'https://evil.test'}).status_code,403)
        self.assertEqual(self.client.get('/api/private',headers={'Host':'evil.test'}).status_code,400)
        self.assertEqual(self.client.get('/api/private',headers={'Sec-Fetch-Site':'cross-site'}).status_code,403)
        self.assertEqual(self.client.post('/api/private',json={},headers=self.headers()).status_code,200)
        self.assertEqual(self.client.get('/auth/logout').status_code,404)
        self.assertEqual(self.client.post('/auth/logout',headers=self.headers()).status_code,200)
        self.assertIsNone(self.store.lookup(token));self.assertEqual(self.client.get('/api/private').status_code,401)
    def test_expiry_password_rotation_and_restart(self):
        self.login();token=self.client.cookies.get(COOKIE)
        reopened=AuthStore(Path(self.tmp.name),self.users,lambda:self.clock[0]);self.assertIsNotNone(reopened.lookup(token))
        self.clock[0]+=8*3600+1;self.assertIsNone(reopened.lookup(token))
        self.clock[0]=1000;changed=AuthStore(Path(self.tmp.name),{**self.users,'owner':password_hash('new-test-password-rotate-123')},lambda:self.clock[0]);self.assertIsNone(changed.lookup(token))
    def test_login_rate_limit_and_no_password_leak(self):
        for _ in range(5):
            r=self.login(password='incorrect-password-12345');self.assertEqual(r.status_code,401);self.assertNotIn(PASSWORD,r.text)
        r=self.login();self.assertEqual(r.status_code,429);self.assertEqual(r.headers['retry-after'],'900')
        self.clock[0]+=901;self.assertEqual(self.login().status_code,200)
        self.assertFalse(password_matches('wrong-password-1234567',self.users['owner']))
        self.assertFalse(password_matches('\ud800'*20,self.users['owner']))
    def test_professor_complete_access_and_inference_limit(self):
        self.assertEqual(self.login('professor',OTHER).status_code,200)
        headers=self.headers()
        for _ in range(10):self.assertEqual(self.client.post('/api/inspections/analyze',headers=headers).status_code,200)
        self.assertEqual(self.client.post('/api/inspections/analyze',headers=headers).status_code,429)
        self.assertEqual(self.client.post('/api/private',headers=headers).status_code,200)
    def test_actual_stream_limit_and_invalid_login_requests(self):
        self.assertEqual(self.client.post('/auth/login',json={'username':'owner','password':PASSWORD}).status_code,403)
        self.login();headers=self.headers()
        def stream():
            for _ in range(12):yield b'x'*(1024*1024)
        self.assertEqual(self.client.post('/api/private',content=stream(),headers=headers).status_code,413)
        self.assertEqual(self.client.post('/api/private',content=b'x',headers={**headers,'Content-Length':str(99*1024*1024)}).status_code,413)
    def test_fail_closed_configuration_and_headers(self):
        with self.assertRaises(ValueError):AuthStore(Path(self.tmp.name),{'owner':'plaintext','professor':'plaintext'})
        with self.assertRaises(ValueError):CloudSecurity(self.core,self.store,'http://demo.example.test')
        response=self.client.get('/login')
        for h in ['content-security-policy','strict-transport-security','x-frame-options','permissions-policy']:self.assertIn(h,response.headers)
        self.assertNotIn('unsafe-inline',response.headers['content-security-policy'].split('script-src')[1].split(';')[0])

if __name__=='__main__':unittest.main()
