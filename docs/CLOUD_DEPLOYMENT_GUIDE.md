# SafeSite AI — private GitHub and Railway deployment

Prepared 7 December 2026. **No remote repository, deployment, paid service or model upload has been activated.** Local `START_SAFESITE.bat` continues to serve the existing compiled application independently of Codex. This guide describes actions to take only after the approval gates below.

## Architecture and storage

One Railway service builds the React frontend, then serves it with FastAPI/CPU YOLO. `Dockerfile` uses a Node build stage and Python runtime; Docker Desktop is not required on the owner's PC. `railway.json` selects that Dockerfile, one replica, `/healthz` readiness and bounded restart attempts. `PORT` is supplied by Railway; Uvicorn binds `0.0.0.0` with one worker. No GPU, Redis, external database or separate frontend hosting is required.

Attach **one persistent volume at `/data`** before startup. It holds `database/safesite.db`, original/annotated photographs in the backend's image folders, `auth/cloud-auth.db`, and `models/safesite_v1.pt`. All must remain on the same persistent volume. The application refuses a missing mount. Its entry point changes ownership only on the mount root, then drops to UID/GID 10001 before serving. Do not scale replicas or workers with this SQLite design. Deployment/restarts can briefly interrupt service.

Cloud data starts clean. No existing local records, photographs or local database are copied. The source package and Docker context exclude model files and runtime data. Never mount the user's local `data` folder as cloud storage.

## Approval gates

1. Read [LICENSING_ASSESSMENT.md](LICENSING_ASSESSMENT.md). Resolve the upstream dataset restriction and choose/approve the source-disclosure or written alternative-license approach. Do not upload the weights merely because they are excluded from Git.
2. Approve the reviewed source file list for upload to a **private** repository named `SafeSite-AI`. Private GitHub alone does not satisfy the AGPL source offer.
3. Approve Railway plan/budget separately. Suggested starting ceiling: $20/month with an earlier $10 alert, subject to actual platform controls and taxes. Do not create/activate billable resources before this approval.

## GitHub authentication and repository creation

1. Sign in to [GitHub](https://github.com/login) yourself; enable MFA. Do not paste passwords, access tokens or recovery codes into chat.
2. After upload approval, create `SafeSite-AI`, select **Private**, and leave automatic README/license/gitignore initialization off. Check the owner/account carefully.
3. Authenticate the installed Git client through its browser/credential-manager flow, GitHub Desktop, or a narrowly scoped credential kept in the credential manager. Never put a token into a remote URL or tracked file. If an additional system application is needed, obtain approval before installing it.
4. Inspect `git diff --cached --name-only` and `git status --ignored`. The source-only preparation uses an explicit allowlist; do not run an indiscriminate force-add. Confirm there are no `.pt`, `.db`, photographs, notebooks, `.env`, backups, test artifacts, virtual environments or secrets.
5. Set a repository-local author identity if needed, commit the reviewed files, add the private HTTPS remote, and push `main` only after approval. Example remote: `https://github.com/YOUR-ACCOUNT/SafeSite-AI.git`. No credential belongs in this URL.

The local Git executable may be used by its full path under `.cache/codex-runtimes/codex-primary-runtime/dependencies/native/git/cmd/git.exe`; no system PATH change is necessary. A clean copy can be generated with `.venv\Scripts\python.exe -m cloud.prepare_package NEW_FOLDER`. It refuses to overwrite an existing folder. This copy is a review artifact, not a declaration that publication is authorized.

## Railway authentication and configuration

1. Sign in to [Railway](https://railway.com) yourself. Connect GitHub and grant the Railway GitHub app access to **only `SafeSite-AI`** where possible. No account credentials should be sent in chat.
2. After hosting approval, select the approved workspace/plan. Create the project/service from the private repository and `main`; pause automatic deployment while configuring prerequisites if the UI permits. A premature build may incur usage; do this only after budget approval. Startup intentionally fails until the required configuration is present.
3. Attach a volume at `/data`. Start with 1 GB if supported, one replica, approximately 1 vCPU and a 2 GB RAM limit. Confirm actual plan limits in the UI. Keep serverless/sleeping behavior off for the demonstration if an always-ready link is required.
4. Generate a Railway HTTPS domain and set `SAFESITE_PUBLIC_ORIGIN` to that exact origin, without a path. Use `https://…up.railway.app`; Railway manages public TLS. Do not expose the internal service port directly. [Railway public networking](https://docs.railway.com/networking/public-networking).
5. Run `.venv\Scripts\python.exe -m cloud.credentials` locally in a private terminal. It prompts for two different 16–256-character passwords and writes only scrypt hashes to a new file outside this project. Choose unique owner/professor passwords, store them in a password manager, and share the professor password privately. Paste the JSON into Railway's `SAFESITE_USERS_JSON` secret variable. Protect the hash file too; do not commit it.
6. Set `SAFESITE_DATA_DIR=/data`. Railway supplies `RAILWAY_VOLUME_MOUNT_PATH` and `PORT`. Keep the CPU/environment values in `cloud/.env.example`; never commit the real configuration.
7. Only after licensing/model approval, set `SAFESITE_LICENSE_APPROVED=agpl` or `enterprise`, and `SAFESITE_MODEL_HOSTING_APPROVED=yes`. For AGPL, set `SAFESITE_SOURCE_URL` to the approved HTTPS download of the exact corresponding source/model materials. A private inaccessible link or placeholder is not acceptable. For Enterprise, retain the written grant privately; a source URL is optional unless the grant requires one.
8. Provision the approved exact model at `/data/models/safesite_v1.pt`, or set a privately managed HTTPS `SAFESITE_MODEL_URL`. Do not embed a token in Git. The downloader enforces HTTPS, exact size and SHA-256, saves atomically, and refuses to replace an existing invalid model. A one-time signed URL may expire after provisioning; remove it from variables after verifying persisted storage. If the volume is later restored without the model, provision it again through an approved channel.
9. Deploy, inspect readiness and logs, and run the acceptance checklist below. This first Linux container build, runtime/mount behavior and real Railway HTTPS remain mandatory verification steps; a Windows test is not a substitute.
10. Enable GitHub automatic deployments from `main` after acceptance. With an AGPL archive source offer, update the corresponding archive for every deployed revision **before** deployment; otherwise keep auto-deployment paused. Do not let automation outrun the source offer. An approved source repository that directly serves every deployed revision can simplify this.

## Security behavior and operating limits

All app pages, APIs, images, exports and API documentation require a server-side session. Only login assets and minimal `/healthz` are public. Both accounts have the complete demonstration workflow and share the same records; this is not a multi-tenant system or an immutable identity audit. Reviewer-name fields remain user-entered attribution.

Passwords use scrypt. Sessions expire after eight hours, use Secure/HttpOnly/SameSite=Strict host-only cookies and hashed token storage, and are revoked on logout or password-hash change. Mutation requests require a session CSRF token and exact origin. Host checks, cross-site rejection, no-store responses, CSP, HSTS and anti-framing headers are enforced. Railway's trusted edge must overwrite forwarded protocol headers; verify HTTPS behavior after deployment.

Limits: five login attempts per account and thirty globally per 15 minutes; 240 authenticated requests/minute/account; ten analysis requests/minute/account; one active inference; maximum 10 MB uploaded image plus bounded multipart overhead; pixel/dimension validation in the backend. Global/account login limits can be exhausted by an attacker, temporarily denying login. These controls are suitable for a small restricted demo, not comprehensive DDoS protection. There is no CAPTCHA, MFA inside the app, password-reset email or per-record access separation.

Use non-sensitive demonstration photographs only. The storage volume persists across deployment, but persistence is not a backup and does not mean automatic application-level encryption. No automatic retention purge is enabled. Monitor remaining disk space; a full volume can stop writes. Do not log credentials or signed model URLs.

## Backups, restore and shutdown

Enable Railway volume backups after budget approval; review their cost and retention. For a consistent manual export, pause writes/service, snapshot the volume, or use SQLite's backup API and copy the referenced photographs together. Include auth storage only in an appropriately protected backup; rotating passwords after restore invalidates old sessions. Keep backup downloads private and outside Git. [Volume documentation](https://docs.railway.com/volumes), [backup documentation](https://docs.railway.com/volumes/backups).

Test a restore into a separate approved temporary environment: verify database integrity, photo linkage and model hash before making it live. Do not overwrite the local database to test cloud restore. Remote volume snapshot/restore has not yet been tested.

After the demonstration, revoke professor access by rotating its hash. Stop the service to reduce compute use; retained volume/backups and plan charges may continue. Export needed records privately before approving deletion. Cancel or downgrade the paid plan separately if appropriate. Never delete a volume merely to stop compute billing without a verified backup and explicit approval.

## Manual acceptance checklist after deployment

- [ ] Exact approved commit and corresponding-source release recorded; model hash matches provenance.
- [ ] Real public HTTPS works on a separate device; HTTP redirects; no mixed content; valid certificate.
- [ ] Missing/incorrect credentials cannot access dashboard, direct photo URL, API, CSV or docs.
- [ ] Both accounts log in; logout and expired/rotated sessions cannot be replayed.
- [ ] Cross-origin/CSRF/oversized/malformed uploads fail safely; no private paths or stack traces in responses.
- [ ] EN and Arabic login, all seven pages, RTL, mobile navigation, forms, reports and CSV work.
- [ ] Upload permitted test image; CPU inference, save, finding review, manual finding, correction, history/search and reporting work.
- [ ] Cloud-processing notice and approved source/attribution links are visible and correct.
- [ ] Redeploy/restart preserves the new cloud records, original/annotated photos, sessions as intended and model.
- [ ] Volume backup/restore succeeds; remaining storage and retention are understood.
- [ ] Measured Linux memory/latency, account usage alert and budget controls are checked in Railway.
- [ ] Professor receives URL and credentials privately; local application and records still work.
