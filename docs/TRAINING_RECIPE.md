# SafeSite V1 training recipe — reconstructed, not executed

This short recipe records the inspected notebook's principal training call. It is not a replacement for the complete preferred training source, original arguments/environment, split manifests and outputs needed for a release review. It does not download data or train anything as part of deployment.

```python
from ultralytics import YOLO

model = YOLO('yolo11n.pt')
model.train(
    data='PATH_TO_THE_CLEARED_V27_EXPORT/data.yaml',
    epochs=30,
    imgsz=640,
    batch=16,
    patience=10,
    mosaic=0.0,
    mixup=0.0,
    seed=42,
    workers=2,
)
```

Owner-reported training environment: Ultralytics 8.4.227, Google Colab, NVIDIA Tesla T4. Original checkpoint: `MyDrive/SafeSite_AI/models/SafeSite_V1/weights/best.pt`. Deployment uses the unchanged downloaded `safesite_v1.pt` on CPU; no retraining or conversion is needed.

The export's offline augmentation remains part of the input dataset despite zero mosaic/mixup here. Other library defaults, hardware, environment versions and randomness may affect reproduction. Do not claim exact reproducibility from this abbreviated recipe. Recover the full run arguments and sanitize the original notebook before an approved source release; retain original evidence privately. See MODEL_PROVENANCE.md and LICENSING_ASSESSMENT.md.
