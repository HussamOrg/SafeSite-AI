# SafeSite AI

**Intelligent PPE Compliance and Safety Management System**  
Turning Safety Data into Smarter Decisions.

Local academic MVP for MBA MIS 611. Real CPU-based image inference is combined with persistent evidence, supervisor review, corrective actions, and management reporting. It does not authorize entry or replace safety supervision.

## Academic cloud deployment

SafeSite V1 runs on Railway with one CPU worker and uses the same YOLO11n checkpoint as the local installation. Academic guests enter via an expiring invitation. Owners can revoke invitations and their sessions by clearing or rotating `SAFESITE_INVITE_SHA256` and redeploying. The public release pairs the deployed revision with its checkpoint, training recipe, notices and dataset attribution. Training images and inspection data remain separate. Upstream dataset permissions discussed in the licensing assessment remain unconfirmed.

The unchanged checkpoint used by this deployment is available in the [SafeSite V1 release](https://github.com/HussamOrg/SafeSite-AI/releases/tag/safesite-v1-academic).

A separate authenticated Railway build is prepared in `cloud/`, `Dockerfile` and `railway.json`. It uses a dedicated persistent volume and leaves this local startup workflow intact. **It has not been deployed.** Model/dataset licensing decisions, upstream permission clarification, upload approval and hosting-budget approval remain required.

Read the [cloud preparation report](docs/CLOUD_DEPLOYMENT_REPORT.md), [deployment and authentication guide](docs/CLOUD_DEPLOYMENT_GUIDE.md), [licensing assessment](docs/LICENSING_ASSESSMENT.md), [model provenance](docs/MODEL_PROVENANCE.md), [model card](docs/MODEL_CARD.md), [dataset attribution](docs/DATASET_ATTRIBUTION.md) and [cost estimate](docs/CLOUD_COSTS.md). The local Git repository has no remote; the proposed GitHub repository is private `SafeSite-AI`. No project-wide license has been selected automatically.

## Start the application

1. Open this project folder in File Explorer.
2. Double-click **START_SAFESITE.bat**.
3. Wait for the CPU model to load. The default browser opens **http://127.0.0.1:8000**.
4. Keep the console window open. Press **Ctrl+C** in it to stop the server safely.

Normal startup uses the existing `.venv` Python and compiled `frontend/dist` files. It requires no Node.js, npm, Codex, Docker, network connection, model download, or frontend development server. A readiness check prevents duplicate launches; another application occupying port 8000 is reported clearly. If needed, set `SAFESITE_PORT` to another available local port before launching.

New installations start empty; this workspace retains its existing records. Test records are isolated from the normal `data` directory. No example safety statistics or fictional AI predictions are included.

## Main workflow

1. Configure organization, site, locations, PPE requirements, and reviewer preference in Settings.
2. Choose New inspection, select a JPG/PNG, add context, and analyze.
3. Review original and annotated evidence, then **Save inspection**. Unsaved drafts are excluded from reports.
4. Enter your supervisor name once per browser session. Confirm findings without mandatory notes, or reject with a selected reason (explain Other).
5. Confirmed findings automatically establish non-compliance, even while other findings remain pending. Warnings and corrective actions are recorded separately.
6. Use **Corrected now** for an immediate correction, and verify completion before resolving. Full-photograph verification is optional.
7. Use History, Violation Management, Overview, and Reports to retrieve records and follow up.

Choose English or العربية in the top bar or Settings. Changes apply immediately and persist in this browser. Arabic uses RTL layout and local Segoe UI/Tahoma fonts; system labels and CSV exports are translated, while user notes, names, IDs, and model classes remain unchanged. Dates use the Gregorian calendar.

Reviewer names provide attribution, **not authentication**. All users with access to this local application share the same capabilities.

## Pages

- Overview: five clickable operational KPIs, PPE categories, attention items, recent inspections, and date filters.
- New AI inspection: drag/drop or file selection, inference, comparison, detections, explicit save.
- Violation management: search/filter, pending/confirmed/rejected evidence, corrective-action access.
- Inspection history: search, date/outcome filters, pagination, photographs, configuration snapshot, review history.
- Reports: date cohorts and day/week/month grouping, formulas, CSV, print-friendly report.
- Settings: organization/site/location, confidence, inference size, PPE requirements, reviewer and pagination preferences.
- About: purpose, MIS role, limitations, and future scope.

## Development and tests

```powershell
cd C:\Users\TOSHIBA\Documents\SafeSite_AI
. .\activate-dev.ps1
npm --prefix frontend ci --no-audit --no-fund
npm --prefix frontend run build
python -m unittest discover -s backend\tests -v
```

`RUN_TESTS.bat` runs the isolated Python suite. `scripts/acceptance.py` additionally exercises a real Edge browser, standalone startup, and actual server restart; it needs the existing bundled Node/Playwright and installed Edge. See `docs/TEST_REPORT.md` for commands and evidence. Browser tests never target normal port 8000.

The existing `requirements.txt`, `requirements-lock.txt`, `.venv`, `.tools`, activation script, and `verify_environment.py` are preserved. Frontend dependency versions are locked in `frontend/package-lock.json`. Existing httpx is used for tests; no optional GPU packages or backend services were added.

## Data and model

- SQLite: `data/database/safesite.db` (WAL enabled; foreign keys enforced).
- Original-view photographs: `data/uploads/`; annotated photographs: `data/annotated/`.
- Uploaded images are orientation-normalized, converted to RGB, and re-encoded without uploaded metadata. Original-view means unannotated visual evidence, not a byte-for-byte forensic archive.
- Limits: 10 MB upload, 16 million pixels, 8192 pixels on either side. Inference is serialized, two PyTorch CPU threads, one server worker.
- Original model: `safesite_v1.pt`, 5,507,546 bytes.
- SHA-256: `d3856ef9f52672036d848899d7591aa532f3019bc992346c3a8b38c9147f97a8`.

Back up the entire `data` directory **after stopping the server**, together with the source and model. Database-only backups omit photographic evidence. No automatic deletion or retention policy is implemented; abandoned drafts also consume local storage.

For V2, place a trusted compatible `.pt` file in the project root and configure `SAFESITE_MODEL` (filename only) and `SAFESITE_MODEL_VERSION` in the server environment. Restart. Class IDs are resolved by the five supported names. No browser-controlled paths, database redesign, frontend changes, or V2 training are needed. Historical records retain the original model hash and configuration.

## Documentation

- [Architecture](docs/ARCHITECTURE.md) and [database schema](docs/DATABASE_SCHEMA.md)
- [API specification](docs/API_SPECIFICATION.md) and [business rules / KPI formulas](docs/BUSINESS_RULES.md)
- [User guide and acceptance checklist](docs/USER_GUIDE.md)
- [Final MVP review and bilingual acceptance report](docs/FINAL_MVP_REVIEW_REPORT.md)
- [Test report](docs/TEST_REPORT.md) and [limitations](docs/LIMITATIONS.md)
- [MIS project overview](docs/MIS_PROJECT_OVERVIEW.md)
- [Future roadmap](docs/FUTURE_ROADMAP.md) and [final development report](docs/FINAL_DEVELOPMENT_REPORT.md)

Do not expose the server to a network or use this academic MVP as certified safety equipment. Realistic construction-photo detection validation remains necessary before operational use.
