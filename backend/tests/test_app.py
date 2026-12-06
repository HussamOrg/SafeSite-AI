"""Isolated API, persistence, business-rule, and real CPU inference acceptance tests."""
import hashlib
import io
import os
from pathlib import Path
import tempfile
import threading
import unittest
import uuid
from types import SimpleNamespace
from unittest.mock import patch

SANDBOX = tempfile.TemporaryDirectory(prefix='safesite-tests-')
os.environ['SAFESITE_DATA_DIR'] = SANDBOX.name
from fastapi.testclient import TestClient
from PIL import Image
from sqlalchemy import select, text
from backend.app.main import create_app
from backend.app.database import Inspection, Detection, Violation, DEFAULTS
from backend.app.inference import service, annotate
from backend.app.rules import assess, validate_review
from backend.app.config import MODEL_PATH, SUPPORTED

def tearDownModule():
    from backend.app.main import app
    app.state.engine.dispose()
    SANDBOX.cleanup()

def image_bytes(size=(320, 240)):
    buffer = io.BytesIO()
    Image.new('RGB', size, '#8798ab').save(buffer, 'PNG')
    return buffer.getvalue()

class FixtureAI:
    """Deterministic test fixtures only. Never used by the production application."""
    def __init__(self):
        self.lock = threading.Lock()
        self.model = object()
        self.version = 'TEST-FIXTURE-NOT-AI'
        self.sha256 = '0' * 64
        self.error = None
        self.detections = []
    def load(self):
        pass
    def predict(self, image, confidence, size):
        return self.detections, 12.34

class RuleTests(unittest.TestCase):
    def d(self, *names):
        return [{'class_name': n, 'confidence': .8, 'box': [1, 1, 20, 30]} for n in names]
    def test_no_detections_and_no_person_are_inconclusive(self):
        for names in ([], ['Hardhat'], ['Safety Vest']):
            self.assertEqual(assess(self.d(*names), DEFAULTS)[0], 'Unable to Verify')
    def test_positive_ppe_never_proves_compliance(self):
        self.assertEqual(assess(self.d('Person', 'Hardhat', 'Safety Vest'), DEFAULTS)[0], 'No Violations Detected')
    def test_missing_ppe_requires_review_even_without_person(self):
        for names in (['NO-Hardhat'], ['NO-Safety Vest'], ['NO-Hardhat', 'NO-Safety Vest']):
            self.assertEqual(assess(self.d(*names), DEFAULTS)[0], 'Pending Review')
    def test_conflicting_evidence_requires_review(self):
        outcome, reason = assess(self.d('Hardhat', 'NO-Hardhat'), DEFAULTS)
        self.assertEqual(outcome, 'Pending Review')
        self.assertIn('Potential', reason)
    def test_disabled_requirement(self):
        self.assertEqual(assess(self.d('NO-Hardhat'), {**DEFAULTS, 'require_hardhat': False})[0], 'Unable to Verify')
    def test_review_consistency(self):
        for status in ('Confirmed', 'Pending Review'):
            with self.assertRaises(ValueError):
                validate_review('Verified Compliant', [SimpleNamespace(review_status=status)])
        with self.assertRaises(ValueError):
            validate_review('Verified Non-Compliant', [])
        validate_review('Verified Compliant', [SimpleNamespace(review_status='Rejected')])

    def test_multiple_pending_and_resolved_confirmed_still_block_compliance(self):
        with self.assertRaises(ValueError):
            validate_review('Verified Compliant', [SimpleNamespace(review_status='Rejected'), SimpleNamespace(review_status='Pending Review')])
        with self.assertRaises(ValueError):
            validate_review('Verified Compliant', [SimpleNamespace(review_status='Confirmed',resolution_status='Resolved')])

class APITests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='safesite-api-')
        self.ai = FixtureAI()
        self.app = create_app(self.temp.name, self.ai)
        self.client = TestClient(self.app)
        self.client.__enter__()
    def tearDown(self):
        self.client.__exit__(None, None, None)
        self.temp.cleanup()
    def analyze(self, key=None, content=None, **fields):
        return self.client.post('/api/inspections/analyze', data={'site_id': 1, 'location': 'Main Entrance', 'request_key': key or str(uuid.uuid4()), **fields}, files={'file': ('test.png', content or image_bytes(), 'image/png')})
    def saved(self, missing=True):
        if missing:
            self.ai.detections = [{'class_name':'NO-Hardhat', 'confidence':.8, 'box':[20,20,120,150]}]
        response = self.analyze()
        self.assertEqual(response.status_code, 201, response.text)
        item = response.json()
        self.assertEqual(self.client.post(f'/api/inspections/{item["id"]}/save').status_code, 200)
        return self.client.get('/api/inspections/'+item['id']).json()
    def test_empty_metrics_and_health(self):
        self.assertEqual(self.client.get('/api/health').json()['status'], 'ok')
        m = self.client.get('/api/dashboard').json()
        self.assertEqual(m['total'], 0)
        self.assertIsNone(m['compliance_rate'])
        self.assertIsNone(m['ai_confirmation_rate'])
    def test_validation_images_and_paths(self):
        self.assertEqual(self.analyze(content=b'not a photograph').status_code, 415)
        self.assertEqual(self.client.post('/api/inspections/analyze',data={'location':'Main Entrance','request_key':'12345678'},files={'file':('x.exe', b'x')}).status_code,415)
        self.assertEqual(self.analyze(content=b'x'*(10*1024*1024+1)).status_code,413)
        self.assertEqual(self.analyze(content=image_bytes((8193,1))).status_code,413)
        self.assertEqual(self.analyze(content=image_bytes((4001,4001))).status_code,413)
        self.assertEqual(self.analyze(location='Unknown location').status_code,422)
        self.assertEqual(self.client.get('/api/images/not-found/original').status_code,404)
        self.assertNotEqual(self.client.get('/api/images/../safesite_v1.pt').status_code,200)
    def test_duplicate_draft_save_and_images(self):
        key = str(uuid.uuid4())
        one, two = self.analyze(key), self.analyze(key)
        self.assertEqual(one.json()['id'], two.json()['id'])
        self.assertEqual(self.analyze(key, notes='different').status_code,409)
        self.assertEqual(self.client.get('/api/dashboard').json()['total'],0)
        identifier = one.json()['id']
        for _ in range(2):
            self.assertEqual(self.client.post(f'/api/inspections/{identifier}/save').status_code,200)
        self.assertEqual(self.client.get('/api/dashboard').json()['total'],1)
        for kind in ('original','annotated'):
            result = self.client.get(f'/api/images/{identifier}/{kind}')
            self.assertEqual(result.status_code,200)
            with Image.open(io.BytesIO(result.content)) as im:
                self.assertEqual(im.size,(320,240))
    def test_failed_and_concurrent_inference(self):
        with patch.object(self.ai,'predict',side_effect=RuntimeError('private path should not leak')):
            response = self.analyze()
        self.assertEqual(response.status_code,503)
        self.assertNotIn('private path',response.text)
        self.assertEqual(list((Path(self.temp.name)/'uploads').iterdir()),[])
        self.ai.lock.acquire()
        try:
            self.assertEqual(self.analyze().status_code,409)
        finally:
            self.ai.lock.release()
    def test_confirmation_action_finalization_and_historical_integrity(self):
        item = self.saved()
        identifier, v = item['id'], item['violations'][0]['id']
        review={'reviewer':'QA Supervisor','notes':'Full photograph reviewed','outcome':'Verified Compliant','photograph_reviewed':True}
        self.assertEqual(self.client.post(f'/api/inspections/{identifier}/reviews',json=review).status_code,409)
        self.assertEqual(self.client.post(f'/api/violations/{v}/review',json={'reviewer':'QA','notes':'Missing hardhat verified','status':'Confirmed'}).status_code,200)
        self.assertEqual(self.client.post(f'/api/inspections/{identifier}/reviews',json=review).status_code,409)
        review['outcome']='Verified Non-Compliant'
        self.assertEqual(self.client.post(f'/api/inspections/{identifier}/reviews',json=review).status_code,200)
        action={'reviewer':'QA','notes':'Corrective action assigned','description':'Provide hardhat','responsible':'HSE','target_date':'2026-12-31','status':'In Progress','resolution_notes':''}
        self.assertEqual(self.client.post(f'/api/violations/{v}/actions',json=action).status_code,201)
        action['status']='Resolved'
        self.assertEqual(self.client.post(f'/api/violations/{v}/actions',json=action).status_code,422)
        action.update(resolution_notes='Hardhat provided and verified', corrective_option='Provide required PPE', correction_verified=True)
        self.assertEqual(self.client.post(f'/api/violations/{v}/actions',json=action).status_code,201)
        updated=self.client.get(f'/api/inspections/{identifier}').json()
        self.assertEqual(updated['outcome'],'Verified Non-Compliant')
        self.assertEqual(len(updated['violations'][0]['actions']),2)
        self.assertEqual(len(updated['detections']),1)
        m=self.client.get('/api/reports').json()
        self.assertEqual((m['confirmed'],m['resolved'],m['open'],m['compliance_rate']),(1,1,0,0))
        self.assertIsNotNone(m['average_resolution_hours'])
    def test_rejection_then_compliance_and_manual_reopen(self):
        item=self.saved(); identifier=item['id']; v=item['violations'][0]['id']
        self.assertEqual(self.client.post(f'/api/violations/{v}/review',json={'reviewer':'QA','notes':'False positive','status':'Rejected','reason':'Incorrect AI detection'}).status_code,200)
        review={'reviewer':'QA','notes':'Complete photograph reviewed','outcome':'Verified Compliant','photograph_reviewed':True}
        self.assertEqual(self.client.post(f'/api/inspections/{identifier}/reviews',json=review).status_code,200)
        self.assertEqual(self.client.get('/api/dashboard').json()['compliance_rate'],100)
        self.assertEqual(self.client.post(f'/api/inspections/{identifier}/manual-findings',json={'reviewer':'QA','notes':'Vest absent in left corner','category':'Safety Vest'}).status_code,201)
        result=self.client.get(f'/api/inspections/{identifier}').json()
        self.assertTrue(result['finalized'])
        self.assertEqual(result['outcome'],'Verified Non-Compliant')
        self.assertEqual(result['violations'][0]['review_status'],'Rejected')
        self.assertEqual(result['violations'][1]['source'],'Human')
        self.assertEqual(len(result['reviews']),3)
        self.assertEqual(self.client.get('/api/dashboard').json()['compliance_rate'],0)
    def test_settings_snapshots_filters_csv_and_restart(self):
        item=self.saved(False); identifier=item['id']
        settings=self.client.get('/api/settings').json()
        for k in ('site_id','model_version','model_ready','model_sha256'):settings.pop(k)
        settings.update(site_name='=FORMULA',require_hardhat=False,confidence=.5)
        self.assertEqual(self.client.put('/api/settings',json=settings).status_code,200)
        self.assertTrue(self.client.get('/api/inspections/'+identifier).json()['config']['require_hardhat'])
        self.ai.detections=[{'class_name':'NO-Hardhat','confidence':.9,'box':[1,1,100,100]}]
        new=self.analyze(notes='@unsafe').json()
        self.assertEqual(new['violations'],[])
        self.client.post('/api/inspections/'+new['id']+'/save')
        csv=self.client.get('/api/reports/export.csv').text
        self.assertIn("'=FORMULA",csv)
        self.assertIn("'@unsafe",csv)
        self.assertEqual(self.client.get('/api/inspections?q=FORMULA').json()['total'],1)
        self.assertEqual(self.client.get('/api/inspections?page_size=1').json()['total'],2)
        self.assertEqual(self.client.get('/api/reports?start=2099-01-01').json()['total'],0)
        self.assertEqual(self.client.get('/api/reports?start=2026-12-31&end=2026-01-01').status_code,422)
        with TestClient(create_app(self.temp.name,self.ai)) as restarted:
            self.assertEqual(restarted.get('/api/dashboard').json()['total'],2)
            self.assertEqual(restarted.get('/api/settings').json()['site_name'],'=FORMULA')
            self.assertEqual(restarted.get(f'/api/images/{identifier}/original').status_code,200)
    def test_security_validation_and_foreign_keys(self):
        self.assertEqual(self.client.get('/api/settings',headers={'Origin':'https://evil.example'}).status_code,403)
        self.assertEqual(self.client.get('/api/health',headers={'Host':'evil.example'}).status_code,400)
        self.assertEqual(self.client.get('/api/settings',headers={'Sec-Fetch-Site':'cross-site'}).status_code,403)
        with self.app.state.sessions() as db:
            self.assertEqual(db.execute(text('PRAGMA foreign_keys')).scalar(),1)
        settings=self.client.get('/api/settings').json()
        self.assertEqual(self.client.put('/api/settings',json={**settings,'model_path':'../../bad.pt'}).status_code,422)
    def test_inconclusive_final_review_and_pending_counts(self):
        item=self.saved(False)
        self.assertEqual(item['outcome'],'Unable to Verify')
        self.assertFalse(item['finalized'])
        result=self.client.post(f'/api/inspections/{item["id"]}/reviews',json={'reviewer':'QA','notes':'No person in image','reason':'No person visible','outcome':'Unable to Verify','photograph_reviewed':True})
        self.assertEqual(result.status_code,200)
        m=self.client.get('/api/reports').json()
        self.assertEqual((m['reviewed'],m['pending'],m['review_completion_rate']),(1,0,100))
        self.assertIsNone(m['compliance_rate'])

class RealAITests(unittest.TestCase):
    def test_model_load_failure_is_sanitized(self):
        from backend.app.inference import InferenceService
        test_service=InferenceService()
        with patch('backend.app.inference.MODEL_PATH',Path(SANDBOX.name)/'missing-private-model.pt'):
            with self.assertLogs('backend.app.inference',level='ERROR'):
                test_service.load()
        self.assertIsNone(test_service.model)
        self.assertNotIn('missing-private-model',test_service.error)

    def test_prediction_threshold_and_unsupported_filter(self):
        from backend.app.inference import InferenceService
        from unittest.mock import MagicMock
        test_service=InferenceService()
        model=MagicMock()
        model.names={0:'Person',1:'Hardhat',2:'Mask'}
        def box(identifier,score):
            return SimpleNamespace(cls=SimpleNamespace(item=lambda:identifier),conf=SimpleNamespace(item=lambda:score),xyxy=[SimpleNamespace(tolist=lambda:[1,2,30,40])])
        model.predict.return_value=[SimpleNamespace(boxes=[box(0,.8),box(1,.1),box(2,.9)])]
        test_service.model=model
        test_service.classes=[0,1]
        detections,_=test_service.predict(Image.new('RGB',(64,64)),.25,640)
        self.assertEqual([d['class_name'] for d in detections],['Person'])
        self.assertEqual(model.predict.call_args.kwargs['device'],'cpu')
        self.assertEqual(model.predict.call_args.kwargs['conf'],.25)
        self.assertEqual(model.predict.call_args.kwargs['classes'],[0,1])

    def test_v2_class_mapping_is_dynamic(self):
        from backend.app.inference import InferenceService
        from unittest.mock import MagicMock
        model=MagicMock()
        model.names={0:'Person',1:'Hardhat',2:'NO-Hardhat',3:'Safety Vest',4:'NO-Safety Vest',5:'Mask'}
        model.to.return_value=model
        with patch('ultralytics.YOLO',return_value=model):
            test_service=InferenceService()
            test_service.load()
        self.assertEqual(test_service.classes,[0,1,2,3,4])
        self.assertEqual({model.names[i] for i in test_service.classes},SUPPORTED)
    def test_real_cpu_inference_integrity_annotations_and_class_filter(self):
        original=hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
        self.assertEqual(original,'d3856ef9f52672036d848899d7591aa532f3019bc992346c3a8b38c9147f97a8')
        with tempfile.TemporaryDirectory(prefix='safesite-real-ai-') as folder:
            with TestClient(create_app(folder, service)) as client:
                self.assertTrue(client.get('/api/model').json()['ready'])
                self.assertEqual({service.model.names[i] for i in service.classes},SUPPORTED)
                self.assertEqual(str(next(service.model.model.parameters()).device),'cpu')
                response=client.post('/api/inspections/analyze',data={'site_id':1,'location':'Main Entrance','request_key':str(uuid.uuid4())},files={'file':('synthetic-smoke.png',image_bytes(),'image/png')})
                self.assertEqual(response.status_code,201,response.text)
                result=response.json()
                self.assertGreater(result['inference_ms'],0)
                for d in result['detections']:
                    self.assertIn(d['class_name'],SUPPORTED)
                    self.assertGreaterEqual(d['confidence'],.25)
                self.assertNotEqual(result['outcome'],'Verified Compliant')
                annotated=client.get(result['annotated_url'])
                self.assertEqual(annotated.status_code,200)
                with Image.open(io.BytesIO(annotated.content)) as im:self.assertEqual(im.size,(320,240))
                print(f'\nREAL CPU SMOKE: {result["inference_ms"]} ms, {result["detection_count"]} supported detections on synthetic blank image. Not an accuracy benchmark.')
                photographs=sorted((Path(__file__).resolve().parents[2]/'data/uploads').glob('*.jpg'))
                if photographs:
                    photograph=photographs[0]; content=photograph.read_bytes(); image_hash=hashlib.sha256(content).hexdigest()
                    response=client.post('/api/inspections/analyze',data={'site_id':1,'location':'Main Entrance','request_key':str(uuid.uuid4())},files={'file':('existing-local-photo.jpg',content,'image/jpeg')})
                    self.assertEqual(response.status_code,201,response.text)
                    actual=response.json();self.assertGreater(actual['inference_ms'],0)
                    self.assertTrue(all(d['class_name'] in SUPPORTED for d in actual['detections']))
                    self.assertEqual(hashlib.sha256(photograph.read_bytes()).hexdigest(),image_hash)
                    print(f'LOCAL PHOTO CPU SMOKE: {actual["inference_ms"]} ms, {actual["detection_count"]} supported detections. Source preserved; no labeled accuracy evaluation.')
        self.assertEqual(hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest(),original)
    def test_annotation_colors_exclude_unsupported(self):
        image=Image.new('RGB',(200,200),'white')
        ds=[{'class_name':'NO-Hardhat','confidence':.9,'box':[20,50,80,130]},{'class_name':'Mask','confidence':.9,'box':[110,50,180,130]}]
        result=annotate(image,ds)
        self.assertEqual(result.size,image.size)
        self.assertEqual(result.getpixel((20,80)),(220,38,38))
        self.assertEqual(result.getpixel((110,80)),(255,255,255))

if __name__=='__main__':unittest.main()
