"""Start the compiled local application without Node.js or Codex."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.request
import webbrowser

ROOT = Path(__file__).resolve().parents[1]

def health(url):
    try:
        with urllib.request.urlopen(url + '/api/health', timeout=2) as response:
            return json.load(response)
    except Exception:
        return None

def main():
    port = int(os.environ.get('SAFESITE_PORT', '8000'))
    url = f'http://127.0.0.1:{port}'
    python = ROOT / '.venv' / 'Scripts' / 'python.exe'
    model = os.environ.get('SAFESITE_MODEL', 'safesite_v1.pt')
    if Path(model).name != model or not model.endswith('.pt'):
        print('Invalid model configuration. Use a .pt filename in the project root.')
        return 1
    for path in (python, ROOT / model, ROOT / 'backend/app/main.py', ROOT / 'frontend/dist/index.html'):
        if not path.is_file():
            print(f'Required project file missing: {path.name}. See README.md.')
            return 1
    existing = health(url)
    if existing and existing.get('application') == 'SafeSite AI':
        print(f'SafeSite AI is already running at {url}. No second server started.')
        if os.environ.get('SAFESITE_NO_BROWSER') != '1':
            webbrowser.open(url)
        return 0
    with socket.socket() as probe:
        try:
            probe.bind(('127.0.0.1', port))
        except OSError:
            print(f'Port {port} is occupied by another application. Close it or choose SAFESITE_PORT.')
            return 1
    env = os.environ.copy()
    env['PYTHONUNBUFFERED'] = '1'
    env['OMP_NUM_THREADS'] = '2'
    env['MKL_NUM_THREADS'] = '2'
    print('Starting SafeSite AI. Loading the CPU model may take a moment.', flush=True)
    process = subprocess.Popen([str(python), '-m', 'uvicorn', 'backend.app.main:app', '--host', '127.0.0.1', '--port', str(port), '--workers', '1'], cwd=ROOT, env=env)
    try:
        for _ in range(180):
            if process.poll() is not None:
                print('The server stopped during startup. Check the message above.')
                return 1
            state = health(url)
            if state:
                print(f'\nSafeSite AI is ready: {url}\nKeep this window open. Press Ctrl+C here to stop safely.', flush=True)
                if not state.get('model_ready'):
                    print('The application is available, but model loading failed. See the server log.')
                if os.environ.get('SAFESITE_NO_BROWSER') != '1':
                    webbrowser.open(url)
                break
            time.sleep(1)
        else:
            print('Startup timed out. Check the server log.')
            return 1
        return process.wait()
    except KeyboardInterrupt:
        print('\nStopping SafeSite AI...')
        return 0
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

if __name__ == '__main__':
    sys.exit(main())
