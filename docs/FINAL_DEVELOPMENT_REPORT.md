> Historical initial MVP report. The current workflows and verified results are documented in [FINAL_MVP_REVIEW_REPORT.md](FINAL_MVP_REVIEW_REPORT.md).

# Final development report

## 1. Overall status

The local SafeSite AI academic MVP is implemented and its core workflows are verified. It is a functional photo-based MIS with real CPU inference, persistence, human review, corrective actions, reporting, settings, and a production frontend. It is not a certified or production-secured safety system. Representative real-photo model validation remains outstanding.

## 2. Delivered functionality and pages

All seven required pages are implemented: Management Dashboard, AI Inspection, Violation Management, Inspection History, Reports & Analytics, Settings, and About. Inspection details include original-view/annotated comparison, immutable AI detections, configuration/model snapshot, reviewer decisions, manual findings, corrective history, and finalization. Dashboard/report values come from saved database records; undefined rates show N/A.

Review status and action resolution are distinct. Rejected predictions remain. Human-created findings have no fabricated AI confidence. Pending findings prevent finalization; confirmed findings prevent compliant outcomes even after resolution. Settings changes preserve historical configurations.

## 3. Startup and local URL

Double-click `START_SAFESITE.bat` in the project folder. The normal address is **http://127.0.0.1:8000**. Keep the startup console open and press Ctrl+C there to stop. One Uvicorn worker serves both the backend and compiled frontend. Normal operation needs no npm, Node, Codex, cloud connection, or separate frontend terminal.

The batch startup, duplicate-server guard, port conflict, and actual restart persistence were tested. OS default-browser opening is implemented; the automated runner suppressed that invocation and used a dedicated Edge instance, so confirm your default-browser association during manual acceptance.

## 4. Architecture and database

React/TypeScript/Vite frontend, semantic components, local CSS and lightweight charts; FastAPI APIs, pure business rules, one CPU YOLO model, SQLAlchemy/SQLite, and separate image files. SQLite has sites, settings, inspections, detections, violations, reviews, and corrective-action tables. Versioned initialization preserves records, enables foreign keys/WAL, and refuses unknown future versions. There is no external database server.

## 5. AI integration and performance

The supplied model loads on CPU. The five supported classes are selected dynamically by name, permitting the specified V2 ID reordering without frontend/database redesign. Unsupported classes are excluded from predictions returned to the UI and from annotated images. Confidence, image size, model version/hash, requirements, dimensions, and elapsed prediction time are recorded. A nonblocking inference lock prevents simultaneous model execution; failures return explicit errors.

Final measured real-model prediction times: **5.67 seconds** in the Python synthetic smoke test and **6.46 seconds** in the synthetic browser workflow. Both images produced zero supported detections. These are execution checks, not accuracy or real-site latency claims. No suitable real construction photographs were available.

## 6. Verification results

- **21/21 backend tests passed**; final suite 15.804 seconds.
- TypeScript checking and final production build passed.
- Actual browser workflow passed on desktop and 390-pixel mobile viewport.
- Confirm/reject decisions and invalid compliance handling passed using explicit isolated QA fixtures.
- CSV download, print generation, settings persistence, model error display, and local API documentation passed.
- Startup with Node/Codex absent from server PATH, duplicate prevention, port conflicts, and true process restart persistence passed.
- Final original-model hash matched; no listeners remained on normal/test ports after teardown.

See `TEST_REPORT.md` for commands, evidence paths, fixed failures, and skipped checks. Test records were never mixed into the normal application database. Normal first startup shows empty states.

## 7. Engineering, UX, MIS, business, and QA review passes

Separate review passes were conducted by the implementing agent, not by an external independent auditor.

**Engineering:** reviewed single-model loading, serialized inference, transaction cleanup, path/reference safety, idempotent saving, frozen historical configuration, process startup, and response contracts. Added typed response schemas, local API docs, offline inference mode, and explicit test engine disposal.

**UI/UX:** inspected rendered desktop and mobile screenshots. Improved explicit form labels, fixed mobile table overflow, added desktop navigation collapse, stabilized record URLs, preserved original-image aspect ratios, and used consistent navigation/status/action hierarchy. Empty states contain no fabricated activity.

**MIS:** verified input–processing–storage–retrieval–human decision–operational control–reporting flow. Added dedicated reviewed/pending/resolved KPI cards and a compliance trend. Documented cohort dates, N/A denominators, inspection-versus-finding units, and the difference between AI agreement and accuracy.

**Business relevance:** centered the interface on entrance inspections and action accountability, avoiding marketing claims, fake authentication, automatic gate authorization, and unsupported expansion. The About page and MIS overview explain realistic use and limitations.

**QA:** exercised incorrect uploads, unavailable inference, duplicates, invalid review combinations, rejected evidence, human missed findings, resolved history, cross-origin requests, CSV formulas, mobile overflow, and restart preservation. Corrected discovered failures and reran relevant checks.

## 8. Screenshots

- `docs/screenshots/dashboard-desktop.png`: genuine empty dashboard.
- `docs/screenshots/inspection-desktop.png`: desktop upload workflow.
- `docs/screenshots/inspection-mobile.png`: responsive mobile upload workflow.
- `docs/screenshots/dashboard-empty-mobile.png`: genuine empty mobile dashboard.

Test-artifact screenshots with synthetic records are explicitly QA evidence and are not presented as real inspection results.

## 9. Known bugs and remaining limitations

No known failing critical/core workflow remains within the tested coverage. This is not a guarantee of absence of defects. Limitations include unauthenticated reviewer identities, unencrypted local data, no role separation or tamper-proof audit chain, single-site configuration, no automatic backups/retention, persistent abandoned drafts without a draft-search page, no exact-byte forensic original upload archive, no reopened resolved-finding workflow, and in-memory cohort aggregation intended for modest local volume.

No representative construction-image accuracy evaluation, large-scale performance evaluation, physical mobile-device test, external security audit, or Arabic translation/RTL validation was performed. Future-scope features were not implemented. See `LIMITATIONS.md`.

## 10. Autonomous decisions and assumptions

- Used one local server and prebuilt static frontend to remove daily Node/Codex dependency.
- Used plain CSS, semantic components, lightweight charts, and lucide icons instead of Tailwind/Recharts to reduce runtime dependencies.
- Included locally hosted Swagger assets as a development dependency so API documentation works offline; optional npm telemetry scripts remained blocked.
- Chose one configurable site with multiple gate/location labels, consistent with excluding advanced multi-site administration.
- Stored normalized unannotated JPEG visual evidence rather than original upload metadata/bytes; preserved image dimensions after orientation normalization.
- Used persistent drafts plus explicit save, UTC date cohorts, finalized inconclusive review semantics, and append-only corrective events.
- Used only synthetic locally generated test images and isolated QA fixtures. Did not download people photographs or access the separate V2 dataset.

## 11. User involvement and next steps

No installation approval or implementation blocker remains. When you return, follow the short checklist in `USER_GUIDE.md`: launch the batch file, set your organization/site, process an authorized real photograph, inspect the evidence, review/finalize, export, and restart. Confirm default browser opening and print layout in your environment.

The most important next step is representative real-photo validation with HSE stakeholders. Evaluate false negatives and false positives before operational reliance. Stronger authentication, audit, retention, and backup controls precede any wider deployment. V2 training remains outside scope.

## 12. Original model integrity

Before and after development: **5,507,546 bytes**.

SHA-256 before and after:

```text
d3856ef9f52672036d848899d7591aa532f3019bc992346c3a8b38c9147f97a8
```

The model was not retrained, overwritten, modified, or deleted. No project/model/photo data was published or uploaded. No system-wide software, GPU runtime, Docker, external database, or unrelated computer setting was added or changed.
