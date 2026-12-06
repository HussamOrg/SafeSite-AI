"""Full core workflow behind cloud authentication, using disposable fixture records."""
import csv
import io
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from starlette.testclient import TestClient
from starlette.middleware.trustedhost import TrustedHostMiddleware
from backend.tests import test_app as fixtures
from backend.app.main import create_app
from .security import AuthStore,CloudSecurity,password_hash
from .test_security import ORIGIN,PASSWORD,OTHER

def tearDownModule():
    # The shared fixtures create an otherwise unused default app at import time.
    from backend.app.main import app
    app.state.engine.dispose()

class CloudIntegrationTests(unittest.TestCase):
    def test_workflow_localization_and_restart_persistence(self):
        with tempfile.TemporaryDirectory(prefix='safesite-cloud-core-') as folder:
            users={'owner':password_hash(PASSWORD),'professor':password_hash(OTHER)}
            ai=fixtures.FixtureAI()
            ai.detections=[{'class_name':'NO-Hardhat','confidence':.8,'box':[20,20,120,150]}]
            def make():
                core=create_app(folder,ai)
                for m in core.user_middleware:
                    if m.cls is TrustedHostMiddleware:m.kwargs['allowed_hosts']=['demo.example.test']
                return CloudSecurity(core,AuthStore(Path(folder)/'auth',users),ORIGIN)
            with TestClient(make(),base_url=ORIGIN) as client:
                self.assertEqual(client.get('/api/dashboard').status_code,401)
                r=client.post('/auth/login',json={'username':'professor','password':OTHER},headers={'Origin':ORIGIN,'X-SafeSite-Login':'1'})
                self.assertEqual(r.status_code,200,r.text)
                client.headers.update({'Origin':ORIGIN,'X-CSRF-Token':r.json()['csrf']})
                self.assertEqual(client.get('/api/dashboard',headers={'Sec-Fetch-Site':'cross-site','Sec-Fetch-Mode':'navigate','Sec-Fetch-Dest':'document'}).status_code,200)
                with patch('PIL.Image.open',side_effect=ModuleNotFoundError('optional HEIF decoder')):
                    bad=client.post('/api/inspections/analyze',data={'site_id':1,'location':'Main Entrance','request_key':'cloud-invalid-unique'},files={'file':('bad.png',b'not an image','image/png')})
                    self.assertEqual(bad.status_code,415,bad.text)
                r=client.post('/api/inspections/analyze',data={'site_id':1,'location':'Main Entrance','request_key':'cloud-integration-unique'},files={'file':('test.png',fixtures.image_bytes(),'image/png')})
                self.assertEqual(r.status_code,201,r.text);identifier=r.json()['id'];url='/api/inspections/'+identifier
                self.assertEqual(client.post(url+'/save').status_code,200)
                item=client.get(url).json();violation=item['violations'][0]['id'];vurl='/api/violations/'+str(violation)
                r=client.post(vurl+'/review',json={'reviewer':'الأستاذ','status':'Confirmed'})
                self.assertEqual(r.status_code,200,r.text)
                r=client.post(vurl+'/actions',json={'reviewer':'الأستاذ','enforcement':'Verbal warning','status':'Resolved','corrective_option':'Provide required PPE','correction_verified':True})
                self.assertEqual(r.status_code,201,r.text)
                for lang in ['en','ar']:
                    r=client.get('/api/reports/export.csv',params={'kind':'violations','lang':lang})
                    self.assertEqual(r.status_code,200);rows=list(csv.reader(io.StringIO(r.content.decode('utf-8-sig'))))
                    self.assertEqual(len(rows),2)
                    if lang=='ar':self.assertTrue(any('\u0600'<=c<='\u06ff' for c in rows[0][0]))
                image=client.get(f'/api/images/{identifier}/original')
                self.assertEqual(image.status_code,200);self.assertTrue(image.headers['content-type'].startswith('image/'))
                self.assertNotEqual(client.get('/api/images/%2e%2e/safesite_v1.pt').status_code,200)
                cookies=client.cookies
            with TestClient(make(),base_url=ORIGIN,cookies=cookies) as client:
                self.assertEqual(client.get('/auth/session').status_code,200)
                item=client.get(url).json();self.assertEqual(item['outcome'],'Verified Non-Compliant')
                self.assertEqual(item['violations'][0]['resolution_status'],'Resolved')
                self.assertEqual(client.get(f'/api/images/{identifier}/original').content,image.content)

if __name__=='__main__':unittest.main()
