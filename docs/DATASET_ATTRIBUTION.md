# Dataset attribution

SafeSite V1 was fine-tuned on **Construction Site Safety**, published by **Roboflow Universe Projects**, [version 27](https://universe.roboflow.com/roboflow-universe-projects/construction-site-safety/dataset/27), listed under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). SafeSite's owner used the YOLOv8-format export to fine-tune YOLO11n. This is an independent academic project; the dataset publishers do not endorse SafeSite.

The original dataset is not bundled with this application. The export contains preprocessing and augmentation described in [MODEL_PROVENANCE.md](MODEL_PROVENANCE.md). The model was fine-tuned; no assertion is made that the dataset was otherwise corrected or relicensed. The archive contains 2,799 images, whereas its README and public listing report 2,801.

## Upstream credits retained from the archive README

The README identifies the following source projects and video sources. Attribution is retained without claiming that their individual permissions have been verified:

- [Personal Protective Equipment Combined Model](https://universe.roboflow.com/roboflow-universe-projects/personal-protective-equipment-combined-model/)
- [People and Ladders](https://universe.roboflow.com/roboflow-universe-projects/people-and-ladders/)
- [Safety Vests](https://universe.roboflow.com/roboflow-universe-projects/safety-vests/)
- [Excavators — Mohamed Sabek](https://universe.roboflow.com/mohamed-sabek-6zmr6/excavators-cwlh0)
- [MIT Indoor Scene Recognition — Popular Benchmarks](https://universe.roboflow.com/popular-benchmarks/mit-indoor-scene-recognition/), credited as negative/background images
- [People Detection General — Mohamed Traore](https://universe.roboflow.com/mohamed-traore-2ekkp/people-detection-general)
- [Construction Madness — Labeler Projects](https://universe.roboflow.com/labeler-projects/construction-madness/)
- YouTube source videos [Dhxf5mm7g1g](https://www.youtube.com/watch?v=Dhxf5mm7g1g) and [rYv9JZ2XBW4](https://www.youtube.com/watch?v=rYv9JZ2XBW4).

**Unresolved upstream restriction:** the [original MIT Indoor Scene Recognition site](https://web.mit.edu/torralba/www/indoor.html) says its images are for research purposes only. The Roboflow aggregate's CC BY label does not by itself establish permission to override that restriction. The exact MIT-derived files present in the training split and the effect on distribution of trained weights have not been established. Request publisher/rightsholder clarification before redistribution; obtain explicit commercial rights or use a separately trained, cleared model for future commercial work.

CC BY 4.0 generally permits adaptation and commercial sharing within the rights granted, with attribution, a license link, retained notices and identification of changes. It does not supply every privacy, publicity or third-party right. See the [license legal code, sections 2, 3 and 5](https://creativecommons.org/licenses/by/4.0/legalcode.en). Do not infer individual worker consent or permission to redistribute a video merely from a dataset listing.

The later Ultralytics Construction-PPE dataset is **not a V1 training source**. Its terms must be assessed separately before any V2 training or deployment.
