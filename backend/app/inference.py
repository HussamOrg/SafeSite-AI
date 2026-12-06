import hashlib
import logging
import threading
import time
from PIL import ImageDraw, ImageFont
from .config import MODEL_PATH, MODEL_VERSION, SUPPORTED

log = logging.getLogger(__name__)
COLORS = {'Person': '#2563eb', 'Hardhat': '#16a34a', 'Safety Vest': '#16a34a', 'NO-Hardhat': '#dc2626', 'NO-Safety Vest': '#dc2626'}

class InferenceService:
    def __init__(self):
        self.model = None
        self.error = None
        self.lock = threading.Lock()
        self.version = MODEL_VERSION
        self.sha256 = ''
        self.classes = []

    def load(self):
        if self.model is not None:
            return
        try:
            import torch
            from ultralytics import YOLO
            torch.set_num_threads(2)
            if not MODEL_PATH.is_file():
                raise FileNotFoundError('Configured model is missing')
            self.sha256 = hashlib.sha256(MODEL_PATH.read_bytes()).hexdigest()
            model = YOLO(str(MODEL_PATH)).to('cpu')
            self.classes = [int(i) for i, name in model.names.items() if name in SUPPORTED]
            if {model.names[i] for i in self.classes} != SUPPORTED:
                raise ValueError('Model does not contain the five required class names')
            self.model = model
        except Exception:
            log.exception('Model initialization failed')
            self.error = 'The configured AI model could not be loaded. Check the local server log and model configuration.'

    def predict(self, image, confidence, size):
        if self.model is None:
            raise RuntimeError(self.error or 'AI model is not ready')
        start = time.perf_counter()
        results = self.model.predict(image, device='cpu', conf=confidence, imgsz=size, classes=self.classes, verbose=False, save=False, max_det=200)
        elapsed = (time.perf_counter() - start) * 1000
        detections = []
        for box in results[0].boxes:
            name = self.model.names[int(box.cls.item())]
            score = float(box.conf.item())
            if name in SUPPORTED and score >= confidence:
                detections.append({'class_name': name, 'confidence': score, 'box': [round(float(v), 2) for v in box.xyxy[0].tolist()]})
        return detections, round(elapsed, 2)

def annotate(image, detections):
    result = image.copy()
    draw = ImageDraw.Draw(result)
    font_size = max(14, min(40, round(max(image.size) / 70)))
    try:
        font = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', font_size)
    except OSError:
        font = ImageFont.load_default(size=font_size)
    line = max(2, round(max(image.size) / 500))
    for detection in detections:
        name = detection['class_name']
        if name not in COLORS:
            continue
        x1, y1, x2, y2 = detection['box']
        color = COLORS[name]
        draw.rectangle((x1, y1, x2, y2), outline=color, width=line)
        label = f"{name} {detection['confidence']:.0%}"
        bounds = draw.textbbox((0, 0), label, font=font)
        w, h = bounds[2] - bounds[0] + 8, bounds[3] - bounds[1] + 8
        x, y = max(0, min(x1, image.width - w)), max(0, y1 - h)
        draw.rectangle((x, y, x + w, y + h), fill=color)
        draw.text((x + 4, y + 4 - bounds[1]), label, fill='white', font=font)
    return result

service = InferenceService()
