# Model card — SafeSite V1

## Identity and purpose

Owner-trained academic model for MBA MIS 611. Artifact `safesite_v1.pt`, 5,507,546 bytes; SHA-256 `d3856ef9f52672036d848899d7591aa532f3019bc992346c3a8b38c9147f97a8`. YOLO11n, initialized from Ultralytics `yolo11n.pt` pretrained on COCO. See [provenance](MODEL_PROVENANCE.md) for evidence, parameters, dataset splits and unresolved records.

Intended use: a small, password-protected academic demonstration of photograph-based construction PPE decision support. CPU inference runs on the server. A human reviews findings and decides outcomes. This is not a certified safety system, emergency warning system, personnel surveillance system or basis for automatic disciplinary action.

## Inputs and outputs

The model accepts images and predicts bounding boxes, class labels and confidence scores for ten training classes. The application uses Person, Hardhat, NO-Hardhat, Safety Vest and NO-Safety Vest. The remaining classes are outside the current PPE workflow. Input validation limits uploads to 10 MB, 16 million pixels and 8,192 pixels on either dimension; supported photographs are decoded and re-encoded by the application.

Missing-PPE detections create potential findings requiring review. Positive PPE detections do not prove every person is compliant, and absence of detections is inconclusive. Confidence scores are not calibrated probabilities of workplace safety. Object-level detections do not reliably associate PPE to individual people.

## Training and evaluation

Fine-tuned in Colab: 30 epochs, 640-pixel input, batch 16, patience 10, seed 42, workers 2, mosaic 0, mixup 0; owner reports Tesla T4 and Ultralytics 8.4.227. The inspected Roboflow v27 export has 2,603 training, 114 validation and 82 test images. It already includes offline augmentation. Split leakage and scene/person independence have not been audited.

No independently verified accuracy, mAP, precision, recall, subgroup fairness, calibration or field-safety performance is claimed. Retained training outputs should be evaluated and attached before making performance claims. Successful CPU loading and synthetic-image inference test operability only; fixture-based application tests do not measure model accuracy.

## Limitations and human oversight

Small, occluded or distant people, lighting, unfamiliar camera angles, motion blur, reflective clothing, unusual helmets and domain shifts can cause misses or false alarms. Training data may not represent Saudi construction sites or all worker demographics. It cannot determine hidden PPE, proper fit, whether equipment is certified or whether a scene is safe. Human reviewers must inspect original evidence; operational use requires independent validation and applicable site procedures.

## Data protection and licensing

Cloud accounts share one demonstration workspace. Use only non-sensitive photographs with appropriate permission. Database records and photographs live on a dedicated persistent volume; they are excluded from Git and source-release artifacts. Local existing records are not migrated automatically. The owner must decide retention and deletion outside the demonstration; no automatic deletion is enabled.

Ultralytics software/base weights are offered under AGPL-3.0 or separate Enterprise terms. No Enterprise license has been purchased. Roboflow lists CC BY 4.0, but an upstream research-only restriction remains unresolved. **This model is not cleared for upload, redistribution or commercial deployment.** Read [licensing assessment](LICENSING_ASSESSMENT.md) and [dataset attribution](DATASET_ATTRIBUTION.md) before release.

## Maintenance

V2 has not been trained. Changes to model weights require a new identity/hash, provenance, evaluation and license review. Preserve V1 unchanged. Report issues to the project owner; public contact details will be selected before release.
