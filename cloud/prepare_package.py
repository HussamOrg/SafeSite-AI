"""Create a fresh, allowlisted source copy. Never uploads or copies runtime records."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def source_files():
    roots=['backend/app','backend/tests','frontend/src','frontend/public','cloud','scripts']
    files=[]
    for name in roots:
        for p in (ROOT/name).rglob('*'):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix in {'.py','.tsx','.ts','.json','.css','.html','.svg','.txt','.md','.js','.mjs'}:
                files.append(p)
    for name in ['LICENSE','Dockerfile','.dockerignore','.gitignore','railway.json','backend/__init__.py','frontend/package.json','frontend/package-lock.json','frontend/tsconfig.json','frontend/vite.config.ts','frontend/index.html','frontend/copy-docs.mjs','cloud/.env.example','requirements.txt','requirements-lock.txt','README.md','START_SAFESITE.bat','RUN_TESTS.bat','activate-dev.ps1','verify_environment.py','scripts/start.py']:
        p=ROOT/name
        if p.is_file():files.append(p)
    files.extend((ROOT/'docs').glob('*.md'))
    return sorted(set(files))

def prepare(destination):
    destination=Path(destination).resolve()
    if destination.exists():raise ValueError('Choose a new empty destination; existing folders are never overwritten.')
    destination.mkdir(parents=True)
    manifest={}
    for p in source_files():
        relative=p.relative_to(ROOT);target=destination/relative
        target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,target)
        manifest[relative.as_posix()]=hashlib.sha256(target.read_bytes()).hexdigest()
    (destination/'.cloud-package').write_text('Isolated source copy; no upload approval implied.\n',encoding='utf-8')
    (destination/'source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print(f'Prepared {len(manifest)} source files; no model, database, photographs or credentials copied.')

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('destination');prepare(parser.parse_args().destination)
