"""Server-controlled paths. Browser settings can never select model paths."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = Path(os.environ.get('SAFESITE_DATA_DIR', ROOT / 'data')).resolve()
MODEL_NAME = os.environ.get('SAFESITE_MODEL', 'safesite_v1.pt')
if Path(MODEL_NAME).name != MODEL_NAME or not MODEL_NAME.endswith('.pt'):
    raise RuntimeError('SAFESITE_MODEL must be a .pt filename in the project root')
MODEL_PATH = ROOT / MODEL_NAME
MODEL_VERSION = os.environ.get('SAFESITE_MODEL_VERSION', Path(MODEL_NAME).stem)
MAX_UPLOAD = 10 * 1024 * 1024
MAX_PIXELS = 16_000_000
MAX_DIMENSION = 8192
SUPPORTED = {'Person', 'Hardhat', 'NO-Hardhat', 'Safety Vest', 'NO-Safety Vest'}
os.environ.setdefault('YOLO_CONFIG_DIR', str(ROOT / '.tools' / 'ultralytics'))
os.environ['YOLO_AUTOINSTALL'] = 'false'
os.environ['YOLO_OFFLINE'] = 'true'
os.environ.setdefault('OMP_NUM_THREADS', '2')
os.environ.setdefault('MKL_NUM_THREADS', '2')

