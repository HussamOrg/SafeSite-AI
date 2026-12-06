# API specification

Base URL: `http://127.0.0.1:8000`. FastAPI generates the canonical schema at `/openapi.json`; request and major response contracts are Pydantic schemas. Frontend types are in `frontend/src/types.ts`. All write bodies reject unexpected fields. Normal error responses use `{ "detail": "human-readable message" }`; validation errors may use FastAPI's structured detail list.

| Method | Endpoint | Behavior |
|---|---|---|
| GET | `/api/health` | Application/database readiness and model-ready flag |
| GET | `/api/model` | CPU model readiness, version, SHA-256, supported names, sanitized load error |
| GET / PUT | `/api/settings` | Read/update configuration and singleton site's locations; browser cannot set paths |
| POST | `/api/inspections/analyze` | Multipart file, site_id, location, optional notes, unique request_key; runs real inference and returns persistent unsaved draft (201) |
| POST | `/api/inspections/{id}/save` | Idempotent explicit save; includes draft in history/reporting |
| GET | `/api/inspections` | Saved history; q, status, start/end dates, page, page_size |
| GET | `/api/inspections/{id}` | Full record with original detections, findings, configuration, review/action history |
| GET | `/api/images/{id}/{original\|annotated}` | Database-referenced image; never arbitrary filesystem paths |
| POST | `/api/inspections/{id}/reviews` | Reviewer, optional notes, outcome, optional reason, photograph_reviewed=true; appends optional full-photo verification |
| POST | `/api/inspections/{id}/manual-findings` | Reviewer, notes, category Hardhat/Safety Vest; confirmed Human finding (201) |
| GET | `/api/violations` | Saved findings register; q, status, category, start/end, pagination |
| GET | `/api/violations/{id}` | Finding detail, evidence references and corrective history |
| POST | `/api/violations/{id}/review` | Reviewer, optional notes, status Confirmed/Rejected, rejection reason; pending findings only |
| POST | `/api/violations/{id}/actions` | Append event: reviewer, enforcement, corrective_option, status, correction_verified, optional description/responsible/target_date/resolution_notes (201) |
| GET | `/api/dashboard` | Database metrics, trends, recent records, outstanding findings |
| GET | `/api/reports` | Same metric definitions; start/end and group day/week/month |
| GET | `/api/reports/export.csv` | kind inspections/violations, lang en/ar, optional start/end; UTF-8 BOM CSV with formula protection |

Example optional full-photograph verification body:

```json
{"reviewer":"Site supervisor","notes":"Complete photograph checked; all potential findings reviewed.","outcome":"Verified Non-Compliant","photograph_reviewed":true}
```

`InspectionOutput` includes UUID/reference, timestamps, saved/finalized flags, site/location, notes, full snapshot, model version/hash, confidence, width/height, inference_ms, AI assessment, human outcome, detection summary, safe image URLs, detailed detections, findings, and reviews. Findings contain separate `review_status` and nullable `resolution_status`, source, optional AI confidence, and append-only action history.

Important statuses: 404 unknown record/image; 409 busy inference, conflicting idempotency key, already-reviewed operation, or inconsistent human decision; 413 oversized upload/dimensions; 415 wrong image type/content; 422 invalid fields/settings; 503 unavailable/failed inference. Unexpected errors are logged locally but sanitized for users.

All date ranges are inclusive UTC inspection creation dates. Page sizes are bounded to 50. No authentication is provided: reviewer text is attribution only. Default localhost binding plus host/origin/fetch-site checks are the deployment boundary. No CORS exemption is enabled. Do not expose these APIs publicly.

The existing outcome response key now returns the derived current outcome. Additional keys: original_outcome, verification_outcome, review_progress, missing_hardhat, missing_vest. Findings add detection_id, box, rejection_reason; actions add enforcement/corrective_option. Internal enums and AI class names remain English and are never localized in JSON. CSV alone supports localized system labels with lang=ar; free-text columns are never translated.
