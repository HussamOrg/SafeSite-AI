# SafeSite V1 model provenance

Recorded 7 December 2026. This record distinguishes owner statements from inspected artifacts. It is not a grant of rights or approval to upload.

## Artifact identity

`safesite_v1.pt`: **5,507,546 bytes**, SHA-256 `d3856ef9f52672036d848899d7591aa532f3019bc992346c3a8b38c9147f97a8`. The existing local file was read, not retrained or altered. CPU loading and inference have passed locally.

The owner states that `MyDrive/SafeSite_AI/models/SafeSite_V1/weights/best.pt` was downloaded and renamed without changing its contents. A byte-for-byte comparison with that original Drive checkpoint has not been performed. The hash above identifies the deployed candidate, not proof of the entire training lineage.

## Training

The owner independently fine-tuned **Ultralytics YOLO11n**, starting from COCO-pretrained `yolo11n.pt`, in Google Colab for MBA MIS 611. The dataset export name contains “YOLOv8”; that describes its export/version label, not the model architecture. The base model is documented by [Ultralytics](https://docs.ultralytics.com/models/yolo11/) and [its model repository](https://huggingface.co/Ultralytics/YOLO11).

| Setting | Reported value |
|---|---|
| Ultralytics | 8.4.227 |
| GPU used for training | NVIDIA Tesla T4 |
| Epochs / image size / batch | 30 / 640 / 16 |
| Patience / workers / seed | 10 / 2 / 42 |
| Mosaic / mixup | 0.0 / 0.0 |

The [original notebook](https://colab.research.google.com/drive/1LYfxFmnGO47eVF3zyugchJNBcEr53euW) was retrieved read-only. Its training cell confirms the base weights and the listed numeric training settings. Version and hardware are owner-reported unless independently recorded in the retained training outputs. The private notebook copy has SHA-256 `2080c540b3927a8472c2791be6adfa52cd4f75141250a9ad494491ef2fc9ae16`. It also contains later experiments; it is **not a sanitized publication artifact**. Do not publish its outputs, private paths or embedded material without review.

## Dataset evidence

[Construction Site Safety, Roboflow Universe Projects, version 27](https://universe.roboflow.com/roboflow-universe-projects/construction-site-safety/dataset/27), export `Construction Site Safety.v27-yolov8.yolov8.zip`, is listed as CC BY 4.0. The original Drive archive was inspected without extracting photographs. SHA-256: `b2aa413f5e3a3691178df94ba0b8000c2bd671791506f945244908311c478adf`.

| Split | Images in the inspected archive |
|---|---:|
| Training | 2,603 |
| Validation | 114 |
| Test | 82 |
| Total | **2,799** |

The public listing and included README report **2,801**. The two-image discrepancy is unresolved; neither number has been silently corrected. Exact split counting does not establish uniqueness, absence of leakage, annotation quality or upstream rights.

Class IDs: 0 Hardhat; 1 Mask; 2 NO-Hardhat; 3 NO-Mask; 4 NO-Safety Vest; 5 Person; 6 Safety Cone; 7 Safety Vest; 8 machinery; 9 vehicle.

The export README records auto-orientation, EXIF removal and 640×640 stretch resizing, plus offline augmented versions with flips, crops, rotations, shear, brightness/exposure changes and blur. Disabling mosaic/mixup during fine-tuning does not remove this earlier augmentation.

The later Construction-PPE download and combined 3,799-image, five-class V2 preparation **were not used for V1**. V2 has not been trained. Do not attribute V2 data or performance to this checkpoint.

## Evidence still needed

Retain the original checkpoint, original pretrained-weight hash, full training arguments and environment, split manifests, training/validation outputs and a sanitized training notebook or script. Reconcile the two-image discrepancy if the publisher can explain it. Obtain upstream licensing clarification described in [LICENSING_ASSESSMENT.md](LICENSING_ASSESSMENT.md). No separate Enterprise agreement, individual image releases or written upstream permissions have been supplied.
