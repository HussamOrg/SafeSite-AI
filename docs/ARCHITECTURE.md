# Architecture

## Local runtime

One Uvicorn worker hosts FastAPI, JSON APIs, protected database-referenced images, and the compiled React application. The small startup supervisor starts that worker, checks readiness, opens the browser, and waits for shutdown. There is no live frontend server in normal operation.

```mermaid
flowchart LR
    Browser[React / TypeScript browser UI] --> API[FastAPI application]
    API --> Rules[Human review and safety rules]
    API --> AI[One YOLO instance / CPU / serialized inference]
    Rules --> DB[(SQLite / SQLAlchemy)]
    AI --> Images[Local unannotated and annotated images]
    API --> Reports[Database-driven analytics / CSV]
    Reports --> DB
    API --> Images
```

## Modules

| Module | Responsibility |
|---|---|
| `backend/app/config.py` | Project paths, server-only model configuration, limits |
| `database.py` | Schema, relationships, SQLite pragmas, initialization |
| `schemas.py` | Validated write contracts and documented response schemas |
| `inference.py` | One model per process, dynamic class mapping, CPU prediction, annotation |
| `rules.py` | PPE requirements, AI assessment, derived outcomes, optional-verification consistency |
| `reporting.py` | Record serialization and management metrics |
| `main.py` | API endpoints, transactions, safe image access, compiled frontend |
| `frontend/src/api.ts` | API errors and request helper |
| `frontend/src/types.ts` | Shared frontend response types |
| `frontend/src/main.tsx` | Routed shell, upload, settings, history, and bilingual navigation |
| `frontend/src/styles.css` | Responsive industrial application design and printing |
| `scripts/start.py` | Startup, readiness, port handling, browser opening, shutdown |

## Request and persistence design

Image analysis validates extension and content, checks dimensions before decoding, normalizes EXIF orientation, snapshots settings, and acquires a nonblocking inference lock. A competing request receives HTTP 409 rather than creating an unbounded inference queue. Only five supported classes reach the UI and annotation service.

Images are saved under generated UUID filenames. The inspection/detections/potential findings are committed in one database transaction. On a normal transaction failure, newly written files are removed. An abrupt OS/process interruption can leave orphan image files; there is no automatic cleanup that might delete evidence. A draft is persistent but excluded from reporting until explicitly saved. The upload request key and payload fingerprint make retries idempotent; save is also idempotent.

Review/action writes are serialized in-process and transactional. Findings and inspection reviews are separate. Corrective actions append history; they do not erase previous events. Settings changes apply only to future inspections. Historical site labels and configuration remain in each inspection snapshot.

## Resource choices

- CPU-only installed PyTorch; `device='cpu'`, two threads, one worker.
- Maximum 200 returned detections, default inference size 640.
- Pagination for inspection and finding tables (maximum 50 per page).
- Standard React/TypeScript/Vite and lucide icons. Plain scoped CSS and lightweight HTML charts replace Tailwind/Recharts to reduce dependencies and bundle cost; no component framework is required.
- Server-side reports currently aggregate the selected inspection cohort in memory. Suitable for a small local academic MVP, not a very large archive.
- No training, camera capture, external inference, cloud storage, Redis, Docker, or database server.

## Local security boundary

Default bind is `127.0.0.1`. Allowed hosts, same-origin checks, browser fetch-site checks, safe filenames, bounded images, typed inputs, CSV formula protection, and security headers reduce accidental exposure. UUID image URLs must reference a real database record and stay inside the selected image directory.

This is not user-level access control. There is no login, role enforcement, encryption at rest, or tamper-resistant audit log. An authorized local process can call the API. Operating-system access and physical computer security remain essential.

## Exception review and localization update

`frontend/src/review.tsx` handles linked SVG detection evidence, fast finding decisions, separate enforcement/correction, and optional full-photo verification. `management.tsx` contains the simplified five-card dashboard and reports. `i18n.ts` provides reactive language switching with centralized en.json/ar.json stable-key resources, locale-aware Gregorian dates/numbers, and explicit system-label translation. App components are shared; no duplicate Arabic business logic exists. Browser localStorage persists language; sessionStorage remembers supervisor attribution. Local Segoe UI/Tahoma fonts require no network.

The server CSV translator reads the same resources and translates only system columns. API enums, model class names, free text, and stored identifiers remain unchanged. The additive migration preserves original fields and derives current outcomes separately. SVG boxes use unchanged original coordinates in both directions; only text/UI layout changes.
