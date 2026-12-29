from .test_integration import fixtures, create_app, AuthStore, CloudSecurity, password_hash, ORIGIN, PASSWORD, OTHER, RESET_PATH, TestClient
import unittest,tempfile
from pathlib import Path
from .visitors import Visitors, COOKIE

class TestVisitors(unittest.TestCase):
    def test_isolation(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder)
            ai=fixtures.FixtureAI()
            ai.detections=[{'class_name':'NO-Hardhat','confidence':.8,'box':[20,20,120,150]}]
            clock=[1000]
            store=AuthStore(root/'auth',{'owner':password_hash(PASSWORD),'professor':password_hash(OTHER)},clock=lambda:clock[0])
            owner=create_app(root,ai)
            app=CloudSecurity(owner,store,ORIGIN)
            app.visitors=Visitors(store,root/'demo',ORIGIN,lambda p:create_app(p,ai))
            a,b=[TestClient(app,base_url=ORIGIN) for _ in range(2)]
            for client in (a,b):
                assert client.get('/',follow_redirects=False).status_code==303
                client.headers.update({'Origin':ORIGIN,'X-CSRF-Token':client.get('/auth/session').json()['csrf']})
                assert client.post(RESET_PATH).status_code==403
            assert a.cookies[COOKIE]!=b.cookies[COOKIE]
            def post(client,n):
                return client.post('/api/inspections/analyze',data={'location':'Main Entrance','request_key':'demo-test-'+str(n)},files={'file':('test.png',fixtures.image_bytes(),'image/png')})
            r=post(a,0)
            self.assertEqual(r.status_code,201,r.text)
            path='/api/inspections/'+r.json()['id']
            assert a.post(path+'/save').status_code==200
            assert a.get(path).status_code==200
            assert b.get(path).status_code==404
            assert b.get('/api/images/'+r.json()['id']+'/original').status_code==404
            assert b.get('/api/reports').json()!=a.get('/api/reports').json()
            assert not any((root/'uploads').iterdir())
            for n in range(1,5):post(a,n)
            assert post(a,5).status_code==429
            assert post(b,0).status_code==201
            clock[0]+=86401
            assert a.get(path).status_code==401
            app.visitors.clean()
            assert not list((root/'demo').iterdir())
            assert (root/'database'/'safesite.db').exists()
            owner.state.engine.dispose()
