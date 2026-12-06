# Licensing clarification drafts — not sent

The owner can send the following questions through the publishers' official contact channels. No messages have been sent on the owner's behalf. Keep personal files and credentials out of the initial request.

## To Roboflow / relevant dataset rights holders

I independently fine-tuned YOLO11n using Construction Site Safety v27, whose Roboflow listing and downloaded README state CC BY 4.0. I plan a noncommercial, password-protected university demonstration hosted on Railway. The archive credits MIT Indoor Scene Recognition background images; MIT's original page states research-only use.

Please confirm:

1. Which v27 files and splits originate from MIT Indoor or other sources with restrictions different from CC BY 4.0?
2. What authorization permits the aggregate CC BY 4.0 grant for those files? Can you provide the applicable notices/permission chain?
3. Is this hosted academic inference use permitted, and may I distribute the resulting fine-tuned weights and necessary training materials under an AGPL-compliant source offer?
4. Are commercial hosted inference and redistribution of those weights permitted, or what additional permission is required?
5. Why does the preserved export contain 2,603 training + 114 validation + 82 test images (2,799), while its README/listing report 2,801?

Dataset: https://universe.roboflow.com/roboflow-universe-projects/construction-site-safety/dataset/27

Archive SHA-256: `b2aa413f5e3a3691178df94ba0b8000c2bd671791506f945244908311c478adf`.

## To Ultralytics / university legal support

I fine-tuned `yolo11n.pt` with Ultralytics 8.4.227 in Colab for MBA MIS 611. I have no Enterprise license. My integrated FastAPI/React application uses the resulting 5,507,546-byte model for CPU inference. I want private GitHub development and a password-protected Railway demonstration for my professor.

Please clarify in writing:

1. Under the applicable AGPL terms, what exact application source, fine-tuned weights, pretrained weights, training/preprocessing code, configuration and training data must be offered to remote users?
2. Is a no-charge corresponding-source archive available to every authenticated remote user sufficient, with their full redistribution rights, or do your applicable terms require public availability?
3. If dataset rights prevent redistribution of some raw training images, can references/checksums and acquisition instructions suffice for those data? If not, what lawful alternative is available?
4. Is there an academic or Enterprise grant covering this existing checkpoint, the already completed fine-tuning, private source, hosted inference and future commercial development? Please specify scope, effective dates, any retroactive coverage and price.
5. What notices and source-offer wording should appear in the deployed application?

An Ultralytics agreement would not resolve separate dataset/image permissions. Please do not treat these questions as acceptance of a paid plan or authorization to publish the model.
