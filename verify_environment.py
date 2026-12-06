"""Verify dependencies and load the existing model on CPU without saving it."""
import hashlib
import importlib
import importlib.metadata
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
os.environ['YOLO_CONFIG_DIR'] = str(ROOT / '.tools' / 'ultralytics')
os.environ['YOLO_AUTOINSTALL'] = 'false'
os.environ['OMP_NUM_THREADS'] = '2'
os.environ['MKL_NUM_THREADS'] = '2'
MODEL = ROOT / 'safesite_v1.pt'
EXPECTED_SHA256 = 'd3856ef9f52672036d848899d7591aa532f3019bc992346c3a8b38c9147f97a8'

def digest():
    return hashlib.sha256(MODEL.read_bytes()).hexdigest()

assert digest() == EXPECTED_SHA256, 'Model differs from original checksum'
packages = {
    'ultralytics': 'ultralytics', 'fastapi': 'fastapi', 'uvicorn': 'uvicorn',
    'python-multipart': 'python_multipart', 'pillow': 'PIL',
    'sqlalchemy': 'sqlalchemy', 'torch': 'torch', 'torchvision': 'torchvision',
}
versions = {}
for distribution, module in packages.items():
    importlib.import_module(module)
    versions[distribution] = importlib.metadata.version(distribution)

import torch
from ultralytics import YOLO
torch.set_num_threads(2)
assert torch.version.cuda is None, 'Expected CPU-only PyTorch'
model = YOLO(str(MODEL)).to('cpu')
assert all(p.device.type == 'cpu' for p in model.model.parameters())
assert digest() == EXPECTED_SHA256, 'Model checksum changed'
print(json.dumps({
    'python': sys.version, 'executable': sys.executable, 'versions': versions,
    'model_loaded': True, 'device': str(next(model.model.parameters()).device),
    'task': model.task, 'classes': model.names,
    'model_size_bytes': MODEL.stat().st_size, 'sha256': digest(),
    'cuda_build': torch.version.cuda, 'cuda_available': torch.cuda.is_available(),
}, indent=2))
