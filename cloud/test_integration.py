"""Full core workflow behind cloud authentication, using disposable fixture records."""
import csv
import io
import sqlite3
import tarfile
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from starlette.testclient import TestClient
from starlette.middleware.trustedhost import TrustedHostMiddleware
from backend.tests import test_app as fixtures
from backend.app.main import create_app
from .history_reset import RESET_PATH, clear_history
from .security import AuthStore,CloudSecurity,password_hash
from .test_security import ORIGIN,PASSWORD,OTHER

def tearDownModule():
    # The shared fixtures create an otherwise unused default app at import time.
    from backend.app.main import app
    app.state.engine.dispose()

class CloudIntegrationTests(unittest.TestCase):
    def test_owner_reset_backup_and_new_inspection(self):
        with tempfile.TemporaryDirectory(prefix='safesite-reset-test-') as folder:
            data=Path(folder)
            ai=fixtures.FixtureAI()
            ai.detections=[{'class_name':'NO-Hardhat','confidence':.8,'box':[20,20,120,150]}]
            core=create_app(data,ai)
            users={'owner':password_hash(PASSWORD),'professor':password_hash(OTHER)}
            store=AuthStore(data/'auth',users)
            cloud=CloudSecurity(core,store,ORIGIN,reset_history=lambda:clear_history(core,ai.lock))
            with TestClient(core) as local, TestClient(cloud,base_url=ORIGIN) as client:
                self.assertEqual(local.post(RESET_PATH,content='DELETE').status_code,404)
                r=local.post('/api/inspections/analyze',data={'location':'Main Entrance','request_key':'before-reset'},files={'file':('test.png',fixtures.image_bytes(),'image/png')})
                self.assertEqual(r.status_code,201,r.text)
                item=r.json(); identifier=item['id']; violation=item['violations'][0]['id']
                self.assertEqual(local.post(f'/api/inspections/{identifier}/save').status_code,200)
                self.assertEqual(local.post(f'/api/violations/{violation}/review',json={'reviewer':'QA','status':'Confirmed'}).status_code,200)
                self.assertEqual(local.post(f'/api/violations/{violation}/actions',json={'reviewer':'QA','enforcement':'Verbal warning','status':'Open'}).status_code,201)
                self.assertEqual(client.post(RESET_PATH,content='DELETE').status_code,401)
                def use_session(user):
                    token,csrf=store.issue(user)
                    client.cookies.set('__Host-safesite-session',token)
                    return {'Origin':ORIGIN,'X-CSRF-Token':csrf}
                self.assertEqual(client.post(RESET_PATH,content='DELETE',headers=use_session('professor')).status_code,403)
                headers=use_session('owner')
                self.assertEqual(client.post(RESET_PATH,content='delete',headers=headers).status_code,400)
                with self.assertLogs('cloud.security',level='ERROR'), patch('cloud.history_reset.backup_history',side_effect=OSError('disk full')):
                    self.assertEqual(client.post(RESET_PATH,content='DELETE',headers=headers).json()['error'],'reset_failed')
                self.assertTrue((data/'uploads'/f'{identifier}.jpg').exists())
                self.assertEqual(local.get(f'/api/inspections/{identifier}').status_code,200)
                r=client.post(RESET_PATH,content='DELETE',headers=headers)
                self.assertEqual(r.status_code,200,r.text)
                with tarfile.open(data/'private-backups'/r.json()['backup']) as archive:
                    self.assertIn(f'uploads/{identifier}.jpg',archive.getnames())
                    self.assertIn(f'annotated/{identifier}.jpg',archive.getnames())
                    snapshot=archive.extractfile('database/safesite.db').read()
                tables=('inspections','detections','violations','reviews','corrective_actions')
                with sqlite3.connect(':memory:') as backup:
                    backup.deserialize(snapshot)
                    for table in tables:
                        self.assertGreater(backup.execute(f'SELECT count(*) FROM {table}').fetchone()[0],0)
                with core.state.engine.connect() as db:
                    for table in tables:
                        self.assertEqual(db.exec_driver_sql(f'SELECT count(*) FROM {table}').scalar(),0)
                    self.assertEqual(db.exec_driver_sql('PRAGMA foreign_key_check').fetchall(),[])
                    self.assertEqual(db.exec_driver_sql('SELECT count(*) FROM settings').scalar(),1)
                self.assertEqual(local.get('/api/dashboard').json()['total'],0)
                self.assertEqual(local.get('/api/reports').json()['total'],0)
                self.assertFalse(list((data/'uploads').iterdir()))
                self.assertFalse(list((data/'annotated').iterdir()))
                r=local.post('/api/inspections/analyze',data={'location':'Main Entrance','request_key':'after-reset'},files={'file':('test.png',fixtures.image_bytes(),'image/png')})
                self.assertEqual(r.status_code,201,r.text)
                self.assertTrue(r.json()['detections'])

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
