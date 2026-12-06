# SafeSite AI licensing assessment

**Assessment date: 7 December 2026. Status: technical research complete for the available evidence; deployment clearance withheld pending the decisions and evidence below.** This is an evidence-based engineering assessment, not a legal opinion. No repository, weights or dataset have been published by this preparation.

## Findings

| Component | Evidence | Consequence |
|---|---|---|
| Ultralytics software and YOLO11 weights | [Repository license](https://github.com/ultralytics/ultralytics/blob/main/LICENSE), [YOLO11 model repository](https://huggingface.co/Ultralytics/YOLO11), [vendor terms](https://www.ultralytics.com/license) | Treat the integrated application and fine-tuned model as subject to the AGPL compliance path unless a written alternative license covers them. No Enterprise agreement exists. |
| Roboflow Construction Site Safety v27 | [Version listing](https://universe.roboflow.com/roboflow-universe-projects/construction-site-safety/dataset/27), inspected ZIP/README | CC BY 4.0 is the publisher's stated license. Retain attribution, changes and notices. It is not proof of every upstream right. |
| MIT Indoor negative images credited by that README | [Original dataset page](https://web.mit.edu/torralba/www/indoor.html) | Original source restricts images to research purposes. This conflicts with an assumption of unrestricted downstream commercial reuse. Image membership and permission chain remain unresolved. |
| YouTube and other upstream image sources | Credits in the retained archive | Individual permissions/releases not supplied. Publication on a platform is not itself a reuse license. |
| SafeSite original application code | Owner's project; no approved project-wide license yet | Do not silently add an AGPL root LICENSE or publish source. Owner must authorize a release and confirm ability to license contributions. |

## What AGPL actually requires

The [AGPL text](https://github.com/ultralytics/ultralytics/blob/main/LICENSE), notably sections 1, 5, 6, 10 and 13, defines Corresponding Source and network source-offer obligations for modified covered programs. Treat SafeSite's integrated Python/Ultralytics application conservatively as a covered combined work. The exact copyright classification of trained weights and training datasets is not settled solely by the license text.

The vendor's published position calls for disclosure of the complete derivative project, including models where applicable, or an Enterprise license. This is the vendor's interpretation; it is broader and more specific about ML projects than the license's general wording. Separating inference into another process, keeping a repository private, charging nothing or calling the service coursework does not establish an exemption. [Ultralytics licensing policy](https://www.ultralytics.com/license).

For an AGPL deployment, prepare a source offer accessible at no charge to every remote user, covering the exact running version. Include application/backend/frontend source, relevant covered dependencies or reliable equivalent source access, modifications, dependency locks, build/install/run scripts, license/copyright notices and required configuration templates. Do not replace this with a link to an inaccessible private repository or an incomplete GitHub snapshot. Preserve recipients' license rights, including redistribution; an NDA or a ban on copying the covered release would be inconsistent with this route.

### Weights and training materials

Conservative release candidate: exact deployed V1 weights and hash, sanitized training script/notebook in the preferred form for modification, complete training arguments/environment, preprocessing/split recipe, dataset version/checksums/attribution and instructions needed to reproduce or modify the model. This does not guarantee bit-identical retraining. The original notebook includes unrelated experiments and private outputs and must be sanitized before release.

It is **not established** that AGPL invariably requires redistribution of every raw training image. Whether particular data is Corresponding Source for a trained model needs legal interpretation and applicable vendor terms. Conversely, it is unsafe to assert that weights and training materials are automatically outside source obligations. Obtain written clarification from Ultralytics or university counsel if proposing to omit them. Do not redistribute raw images to satisfy a guessed obligation when their upstream permissions are unresolved. If the required source cannot lawfully be supplied, do not deploy via that route.

### Does password protection or academic use change this?

Password protection reduces audience and protects inspection data; the professor still interacts with the service remotely. Academic/noncommercial intent is not an automatic AGPL exception. Section 13 focuses on remote users, not a mandatory public GitHub repository: a private development repository can coexist with a compliant source offer to users. However, the vendor expressly promotes full public project disclosure, and recipients may redistribute. Resolve any proposed narrower arrangement in writing instead of treating account access as a licensing workaround.

## Dataset rights are a separate issue

CC BY 4.0 permits commercial reuse within the rights actually licensed, while requiring attribution and other conditions. It does not guarantee all privacy/publicity or upstream rights. See [CC BY legal code](https://creativecommons.org/licenses/by/4.0/legalcode.en). The MIT source's research-only language makes a blanket “commercially cleared” conclusion inappropriate. A narrowly academic demonstration may fit research intent, but permission for hosted inference and redistribution of derived weights has not been established here. An Ultralytics Enterprise license would not cure dataset-rights gaps.

## Proposed deployment choices

**Preferred while preserving confidentiality and future commercial options:** keep development local/private; ask Ultralytics for written Enterprise or academic permission explicitly covering the existing YOLO11n-derived V1 weights, past fine-tuning, private application, Railway hosting, professor access, and intended future commercial use. Obtain dataset-publisher/upstream clarification separately. Approve any quoted fee separately. No claim is made that a later purchase automatically covers past activity.

**Lower-cost open-source academic route, only after clearance and owner approval:** keep `SafeSite-AI` private for development, and provide an approved sanitized AGPL release archive/repository and exact model materials through a prominent source link. Obtain the unresolved dataset/weight-distribution clarification first. Keep inspection records, photographs, credentials, notebook outputs and unrelated private files out of the release. Make the source correspond to every deployed revision; pause automatic deployments when the source archive has not been updated.

AGPL permits commercial activity, but previously granted recipient rights cannot simply be withdrawn later. The owner may license code they own under additional terms in future; third-party software, weights, contributions and dataset rights must independently permit that future product. A future model trained on properly cleared data with an appropriate base-model license is another option, but retraining is outside this task and has not occurred.

## Required decisions and records before upload/deployment

1. Owner selects the open-source or written alternative-license route and explicitly authorizes the resulting disclosures. Approval alone does not resolve third-party rights.
2. Resolve the Roboflow/MIT upstream restriction: identify affected files/splits, retain the original notices, ask the publisher/rightsholder whether the aggregate license covers those files and whether hosted academic inference and redistribution of V1 weights are permitted. Clarify commercial rights separately.
3. Preserve full training records and sanitize the actual preferred training source. Reconcile the two-image count discrepancy; it is a provenance issue, not evidence of permission.
4. For AGPL, approve the exact release contents and source-delivery mechanism. For Enterprise, retain the signed grant and verify its scope. Review any required corresponding-data issue with university counsel/vendor.
5. Confirm rights to demonstration photographs and applicable university policies. No local workplace photographs are selected for cloud upload.
6. Separately approve Railway spending and authenticate accounts. Only then create/push the private remote, provision model assets, and activate hosting.

Local configuration, tests and documentation can continue before these decisions. The current cloud entry point deliberately refuses startup without explicit licensing/model-hosting configuration, and an AGPL configuration additionally requires a source URL. Environment flags are operational gates, **not proof of legal compliance**.
