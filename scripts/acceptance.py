"""Run compiled browser workflow and process restart checks in an isolated data directory."""
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
from PIL import Image
import psutil

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
ARTIFACTS = ROOT / 'test-artifacts'
ARTIFACTS.mkdir(exist_ok=True)
URL = 'http://127.0.0.1:8001'

def get(path):
    with urllib.request.urlopen(URL + path, timeout=3) as result:
        return json.load(result)

def stop(process):
    if process.poll() is not None:
        return
    parent = psutil.Process(process.pid)
    children = parent.children(recursive=True)
    for p in children:
        try:p.terminate()
        except psutil.NoSuchProcess:pass
    process.terminate()
    process.wait(timeout=15)
    psutil.wait_procs(children, timeout=15)

def seed_review_fixture(folder):
    from backend.app.database import initialize, Inspection, Detection, Violation, DEFAULTS
    engine,sessions=initialize(Path(folder))
    identifier=str(uuid.uuid4())
    for location in ('uploads','annotated'):
        Image.new('RGB',(320,240),'#ededed').save(Path(folder)/location/(identifier+'.jpg'))
    with sessions.begin() as db:
        db.add(Inspection(id=identifier,request_key=identifier,request_hash='0'*64,saved=True,site_id=1,
            site_name='ISOLATED QA FIXTURE',location='Not a real site',notes='DETERMINISTIC TEST FIXTURE, NOT MODEL PREDICTIONS OR REAL VIOLATIONS.',
            config=DEFAULTS.copy(),model_version='QA-FIXTURE-NOT-AI',model_sha256='0'*64,confidence=.25,inference_ms=0,
            width=320,height=240,original=identifier+'.jpg',annotated=identifier+'.jpg',ai_assessment='QA fixture only',outcome='Pending Review'))
        db.flush()
        for name,category in [('NO-Hardhat','Hardhat'),('NO-Safety Vest','Safety Vest')]:
            d=Detection(inspection_id=identifier,class_name=name,confidence=.8,box=([20,20,100,100] if category=='Hardhat' else [180,100,280,210]));db.add(d);db.flush()
            db.add(Violation(inspection_id=identifier,detection_id=d.id,category=category,confidence=.8))
    engine.dispose()
    return identifier

def main():
    with socket.socket() as probe:
        try:probe.bind(('127.0.0.1',8001))
        except OSError:raise RuntimeError('Test port 8001 is occupied; no existing process will be stopped.')
    node = shutil.which('node')
    if not node:raise RuntimeError('Node is required only to run the optional browser tests.')
    Image.new('RGB',(640,480),'#8798ab').save(ARTIFACTS / 'synthetic-smoke.png')
    with tempfile.TemporaryDirectory(prefix='safesite-browser-') as folder:
        env=os.environ.copy()
        env.update(SAFESITE_DATA_DIR=folder, SAFESITE_PORT='8001', SAFESITE_NO_BROWSER='1', PYTHONUNBUFFERED='1')
        # Deliberately exclude Node and Codex from the server's PATH.
        env['PATH']=str(Path(os.environ['SystemRoot'])/'System32')
        def start(log_name):
            log=open(ARTIFACTS/log_name,'w',encoding='utf-8')
            process=subprocess.Popen([str(Path(os.environ['SystemRoot'])/'System32/cmd.exe'),'/c',str(ROOT/'START_SAFESITE.bat')],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
            try:
                for _ in range(150):
                    if process.poll() is not None:raise RuntimeError('Test server exited; inspect '+log_name)
                    try:
                        if get('/api/health')['model_ready']:return process,log
                    except Exception:pass
                    time.sleep(1)
                raise RuntimeError('Test server readiness timed out')
            except BaseException:
                stop(process);log.close();raise
        process,log=start('startup.log')
        try:
            assert get('/api/dashboard')['total']==0
            print('PASS standalone startup without Node or Codex on PATH',flush=True)
            duplicate=subprocess.run([sys.executable,str(ROOT/'scripts/start.py')],cwd=ROOT,env=env,capture_output=True,text=True,timeout=20)
            assert duplicate.returncode==0 and 'already running' in duplicate.stdout
            print('PASS duplicate server prevention',flush=True)
            identifier=seed_review_fixture(folder)
            result=subprocess.run([node,str(ROOT/'scripts/mvp-browser-test.mjs')],cwd=ROOT,env={**os.environ,'SAFESITE_TEST_URL':URL,'SAFESITE_REVIEW_FIXTURE':identifier},timeout=360)
            if result.returncode:raise RuntimeError('Browser acceptance failed')
            before=get('/api/dashboard')
            identifier=get('/api/inspections')['items'][0]['id']
        finally:
            stop(process);log.close()
        process,log=start('restart.log')
        try:
            after=get('/api/dashboard')
            assert (before['total'],before['confirmed'],before['resolved'])==(after['total'],after['confirmed'],after['resolved'])
            assert get('/api/settings')['organization']=='QA Isolated Workspace'
            assert get('/api/inspections/'+identifier)['saved']
            with urllib.request.urlopen(URL+'/api/images/'+identifier+'/annotated') as image:assert image.status==200
            print('PASS persisted records, settings, and images after actual server restart',flush=True)
            language=subprocess.run([node,str(ROOT/'scripts/restart-language-test.mjs')],cwd=ROOT,env={**os.environ,'SAFESITE_TEST_URL':URL},timeout=45)
            if language.returncode:raise RuntimeError('Restart language persistence failed')
        finally:
            stop(process);log.close()
        with socket.socket() as occupied:
            occupied.bind(('127.0.0.1',8001));occupied.listen()
            conflict=subprocess.run([sys.executable,str(ROOT/'scripts/start.py')],cwd=ROOT,env=env,capture_output=True,text=True,timeout=15)
            assert conflict.returncode==1 and 'occupied' in conflict.stdout
        print('PASS clear port conflict handling',flush=True)
        (ARTIFACTS/'startup-results.json').write_text(json.dumps({'standalone_startup':True,'duplicate_prevention':True,'restart_persistence':True,'port_conflict':True,'browser':True},indent=2),encoding='utf-8')

if __name__=='__main__':main()
