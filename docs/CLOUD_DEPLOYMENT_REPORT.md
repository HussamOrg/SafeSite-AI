# SafeSite AI cloud preparation report

Date: 7 December 2026. **Status: local preparation and testing completed; not online.** No source/model upload, remote repository, paid hosting activation or public URL exists from this work.

## Resumed work and scope

The existing MVP, bilingual UI, persistent local records and standalone production launcher were already implemented. They were inspected and retained. Cloud preparation adds a separate authenticated build and deployment configuration rather than replacing the local application. The source change to the existing backend is a small image-decoder fix; `.gitignore` and README were updated. The original frontend source/build, local launcher, model and inspection evidence are preserved.

| Requirement | Result |
|---|---|
| Model provenance and attribution | Completed documents; original notebook and dataset archive inspected read-only; actual split counts and hashes recorded. |
| Licensing assessment | Completed for available evidence; unresolved upstream research-only restriction and licensing choice prevent deployment clearance. |
| Model card / third-party notices | Completed, including intended use, limitations, unverified accuracy, dependency inventory and retained licenses. |
| Private GitHub preparation | Local `main` repository initialized; explicit source allowlist staged and audited; no commit, remote, authentication or push performed. Proposed remote name: `SafeSite-AI`, private. |
| Railway configuration | Dockerfile, Railway config, CPU/headless dependency lock, fail-closed entry point, model integrity/provisioning and environment template prepared. |
| Online protections | Owner/professor authentication, hashed passwords/sessions, CSRF/origin/host checks, secure cookies, expiry/logout, bounded uploads, rates, headers and one-inference limit implemented and locally tested. |
| Persistent storage | `/data` volume layout and mount/privilege checks implemented; database/photo/session persistence tested locally. Actual Railway volume provisioning and restore pending approval. |
| Localization | Cloud login, notices, attribution and account controls translated; existing EN/Arabic app retained and browser checked. |
| Costs and instructions | Resource measurements, current rates, provisional budget, account authentication steps, licensing clarification drafts and manual checklist documented. |

## Actual verification results

- **36 Python tests passed** in the final combined run: 26 existing backend/rule/MVP/migration tests, seven authentication/security tests, one authenticated end-to-end core workflow, and two model-provisioning/integrity tests. The security suite was rerun after an additional malformed-Unicode password guard: seven passed.
- The authenticated integration test covered professor access, valid/invalid image handling, analyze/save, confirmation, verified correction, EN/Arabic CSV, protected photograph retrieval, traversal rejection, and database/photo/session preservation across an application restart.
- Production cloud frontend: TypeScript checking and Vite build passed. Main application bundle approximately 359 kB / 116 kB gzip; Swagger assets are additional. No original local frontend files were replaced.
- Real Edge with **local HTTPS** and a temporary self-signed certificate: EN/Arabic login; seven pages in each language at 1440- and 390-pixel widths (28 page/viewport combinations); RTL and account-label updates; no horizontal overflow; actual CPU analysis/save; malformed upload rejected with 415 after YOLO initialization; logout blocks private API; no JavaScript page errors. Screenshots were inspected. Certificate trust was bypassed only in this isolated test browser; actual Railway certificate/edge behavior is untested.
- Real CPU tests loaded the unchanged model and performed synthetic inference and a read-only local photograph smoke test. The photograph produced 12 supported detections in that run. These checks do **not** establish detection accuracy or field safety performance.
- Linux x86-64/Python 3.13 wheel resolution passed for **51 packages**. torch/torchvision resolve to CPU versions; OpenCV/Ultralytics use the documented headless variants. No CUDA, cuDNN or cuBLAS packages were resolved. This was a dry run, not installation into the local application environment and not a Linux container execution test.
- Local data preservation: all rows match the pre-cloud SQLite snapshot; integrity check is `ok`, foreign-key check has no errors. Preserved counts: 6 inspections, 53 detections, 14 violations, 15 reviews, 4 corrective actions, 1 site, 1 settings record. All **12 photographs** are byte-identical.
- 114 baseline files checked: only the intended existing-file changes (`backend/app/main.py`, `.gitignore`, README) differ. Model remains **5,507,546 bytes**, SHA-256 `d3856ef9f52672036d848899d7591aa532f3019bc992346c3a8b38c9147f97a8`.
- The unchanged `START_SAFESITE.bat` was launched independently in a hidden process after applying the decoder fix. Port 8000 reports healthy CPU model readiness and serves the exact existing production index; all database rows still match the backup after restart. The normal local app is running; the isolated cloud browser-test server was stopped.
- Final Git/source-package audit: 98 allowlisted files staged on local `main`, no remote or commit, and no model, photographs, database, credentials, notebook, virtual environment or test evidence included.

Test evidence stays private under `test-artifacts/cloud/`: `all-tests.txt`, `security-tests-final.txt`, `browser-results.json`, `browser-tests-tls.txt`, `frontend-build.txt`, `linux-resolution.json`, `resources.json`, `preservation.json`, `git-audit.json`, screenshots and launcher logs. These are excluded from Git and Docker contexts.

## Defect fixed during testing

Ultralytics patches Pillow's global image opener with optional HEIF support. After model loading, malformed input could trigger a missing optional-module import instead of the expected unsupported-image response. The backend now retains Pillow's native opener before YOLO loads. JPEG/PNG support remains unchanged; invalid inputs return 415, and no new decoder dependency was installed. Fixture and real HTTPS/YOLO tests verify this regression.

## Licensing conclusion and remaining blockers

The Roboflow v27 archive states CC BY 4.0 but credits MIT Indoor images whose original site restricts use to research. That unresolved permission chain prevents declaring the current model cleared for redistribution or commercial use. Academic intent and login protection do not automatically remove AGPL or dataset obligations. Enterprise permission from Ultralytics would not clear third-party dataset rights.

Recommended next decision: seek written permission covering the existing model and intended academic/private deployment, plus upstream dataset clarification, while keeping GitHub development private. Alternatively, after rights clarification, approve a sanitized AGPL application/model source release with a prominent accessible source offer. The original notebook still needs a full sanitization/source-completeness review before publication; the reconstructed training recipe is deliberately not represented as complete corresponding training source. See [LICENSING_ASSESSMENT.md](LICENSING_ASSESSMENT.md) and the ready-to-send [clarification drafts](LICENSING_CLARIFICATION_REQUESTS.md).

Further blockers require owner action or an approved remote environment:

1. Licensing decision, upstream clarification and explicit source/model upload authorization.
2. Owner-authenticated GitHub and Railway accounts; no credentials should be pasted into chat.
3. Hosting approval. Provisional estimate **$5–15/month**, with a suggested $20 ceiling/$10 alert subject to actual controls, taxes and usage. No charges or budget controls have been activated.
4. First Linux container build and Railway deployment; measure image size/RAM/latency, verify UID/mount permissions and real HTTPS, configure and test volume backups/restore. No Docker engine was installed on the PC, so these results are not claimed.
5. Complete the post-deployment professor acceptance checklist and share credentials privately.

## Known limitations

This is a small single-replica academic demonstration, not a hardened multi-tenant production service. Both accounts share full workflow access; reviewer names are editable attribution, not immutable account identity. No application MFA, password-reset email, distributed rate limiting, automated retention, storage quota enforcement, independent penetration test or DDoS guarantee is provided. Account/global login limits can temporarily deny legitimate login after abuse. Representative labeled evaluation remains necessary before operational safety use.

The source-release license is intentionally not assigned automatically. A private development repository is compatible with future development, but does not alone fulfill network source obligations. Previously released AGPL recipient rights cannot be withdrawn simply by making a later version private.

## Manual acceptance

The step-by-step GitHub/Railway authentication, variable setup, persistent-storage procedure, backup/restore and post-deployment checklist are in [CLOUD_DEPLOYMENT_GUIDE.md](CLOUD_DEPLOYMENT_GUIDE.md). The measured resource evidence and pricing assumptions are in [CLOUD_COSTS.md](CLOUD_COSTS.md). Local startup remains `START_SAFESITE.bat`; cloud startup must use the separate cloud entry point only after the approval gates.
