"""Regression coverage for exception review, localization, and additive migration."""
import csv
from contextlib import closing
import io
import json
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from backend.tests import test_app as fixtures
from backend.app.database import initialize

class MVPTests(unittest.TestCase):
    setUp = fixtures.APITests.setUp
    tearDown = fixtures.APITests.tearDown
    analyze = fixtures.APITests.analyze
    saved = fixtures.APITests.saved
    def test_outcome_pending_independence_and_linked_evidence(self):
        self.ai.detections=[{'class_name':n,'confidence':.8,'box':b} for n,b in [('NO-Hardhat',[10,10,50,70]),('NO-Safety Vest',[100,80,160,200]),('Person',[5,5,200,230])]]
        item=self.saved(False); one,two=item['violations']; url='/api/inspections/'+item['id']
        self.assertEqual(one['box'],[10,10,50,70]); self.assertNotEqual(one['detection_id'],two['detection_id'])
        r=self.client.post(f'/api/violations/{one["id"]}/review',json={'reviewer':'مشرف الاختبار','status':'Confirmed'})
        self.assertEqual(r.status_code,200,r.text)
        current=self.client.get(url).json()
        self.assertEqual((current['outcome'],current['potential_findings'],current['finalized']),('Verified Non-Compliant',1,False))
        m=self.client.get('/api/dashboard').json()
        self.assertEqual((m['potential'],m['confirmed'],m['open'],m['ai_reviewed'],m['ai_confirmation_rate']),(1,1,1,1,100))
        self.assertEqual(self.client.get('/api/violations?status=Pending%20Review').json()['total'],1)
        review={'reviewer':'QA','outcome':'Verified Compliant','photograph_reviewed':True}
        self.assertEqual(self.client.post(url+'/reviews',json=review).status_code,409)
        self.assertEqual(self.client.get(url).json()['detections'],item['detections'])

    def test_rejection_reason_other_and_optional_verification(self):
        item=self.saved(); v=item['violations'][0]; url='/api/inspections/'+item['id']
        body={'reviewer':'QA','status':'Rejected'}
        self.assertEqual(self.client.post(f'/api/violations/{v["id"]}/review',json=body).status_code,422)
        self.assertEqual(self.client.post(f'/api/violations/{v["id"]}/review',json={**body,'reason':'Other'}).status_code,422)
        r=self.client.post(f'/api/violations/{v["id"]}/review',json={**body,'reason':'Required PPE is present'})
        self.assertEqual(r.status_code,200,r.text)
        current=self.client.get(url).json()
        self.assertEqual(current['outcome'],'No Confirmed Violations')
        self.assertEqual(current['detections'],item['detections'])
        self.assertEqual(self.client.post(url+'/reviews',json={'reviewer':'QA','outcome':'Verified Compliant','photograph_reviewed':True}).status_code,200)
        self.assertEqual(self.client.get(url).json()['outcome'],'Verified Compliant')

    def test_warning_is_separate_from_immediate_resolution(self):
        item=self.saved(); v=item['violations'][0]; url=f'/api/violations/{v["id"]}'
        self.client.post(url+'/review',json={'reviewer':'QA','status':'Confirmed'})
        body={'reviewer':'QA','enforcement':'Verbal warning','status':'Open'}
        self.assertEqual(self.client.post(url+'/actions',json=body).status_code,201)
        self.assertEqual(self.client.get(url).json()['resolution_status'],'Open')
        self.assertEqual(self.client.post(url+'/actions',json={**body,'status':'Resolved','correction_verified':True}).status_code,422)
        r=self.client.post(url+'/actions',json={**body,'status':'Resolved','corrective_option':'Provide required PPE','correction_verified':True})
        self.assertEqual(r.status_code,201,r.text)
        self.assertEqual(r.json()['resolution_status'],'Resolved')
        self.assertEqual(self.client.get('/api/inspections/'+item['id']).json()['outcome'],'Verified Non-Compliant')
        self.assertEqual(self.client.get('/api/reports').json()['resolution_rate'],100)

    def test_manual_excluded_from_ai_metrics_arabic_search_and_exports(self):
        self.ai.detections=[{'class_name':'Person','confidence':.8,'box':[10,10,50,100]}]
        item=self.saved(False); url='/api/inspections/'+item['id']
        self.assertEqual(item['outcome'],'No Violations Detected')
        note='سترة مفقودة عند البوابة — نص محفوظ'
        r=self.client.post(url+'/manual-findings',json={'reviewer':'المشرف','category':'Safety Vest','notes':note})
        self.assertEqual(r.status_code,201,r.text)
        self.assertIsNone(r.json()['box']); self.assertIsNone(r.json()['detection_id'])
        self.assertEqual(self.client.get('/api/violations',params={'q':'البوابة'}).json()['total'],1)
        m=self.client.get('/api/reports').json();self.assertEqual(m['confirmed'],1);self.assertEqual(m['ai_reviewed'],0);self.assertIsNone(m['ai_confirmation_rate'])
        for lang in ['en','ar']:
            response=self.client.get('/api/reports/export.csv',params={'kind':'violations','lang':lang})
            self.assertTrue(response.content.startswith(b'\xef\xbb\xbf'))
            rows=list(csv.reader(io.StringIO(response.content.decode('utf-8-sig'))))
            self.assertEqual(rows[1][11],note);self.assertEqual(rows[1][1],item['id'])
            if lang=='ar':self.assertTrue(any('\u0600'<=c<='\u06ff' for c in rows[0][0]));self.assertNotEqual(rows[1][8],'Confirmed')
        self.assertEqual(self.client.get('/api/reports?start=2099-01-01').json()['total'],0)

class MigrationTests(unittest.TestCase):
    def test_existing_snapshot_preserved_and_migration_idempotent(self):
        backup=Path(__file__).resolve().parents[3]/'SafeSite_AI_backups'/'20261206-213714'
        manifest=json.loads((backup/'preservation-manifest.json').read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory(prefix='safesite-migration-') as folder:
            root=Path(folder);(root/'database').mkdir();shutil.copy2(backup/'safesite.db',root/'database/safesite.db')
            for _ in range(2):
                engine,_=initialize(root);engine.dispose()
                with closing(sqlite3.connect(root/'database/safesite.db')) as db:
                    self.assertEqual(db.execute('PRAGMA user_version').fetchone()[0],2)
                    self.assertEqual(db.execute('PRAGMA integrity_check').fetchone()[0],'ok')
                    self.assertEqual(db.execute('PRAGMA foreign_key_check').fetchall(),[])
                    for name,table in manifest['tables'].items():
                        columns=','.join('"'+c+'"' for c in table['columns'])
                        rows=[list(r) for r in db.execute(f'SELECT {columns} FROM "{name}" ORDER BY id')]
                        self.assertEqual(rows,table['rows'],name)
            self.assertEqual(len(list((root/'database').glob('*.bak'))),1)

def tearDownModule():
    fixtures.tearDownModule()

if __name__=='__main__':unittest.main()
