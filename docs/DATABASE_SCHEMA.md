# Database schema

SQLite schema version **2**, stored in `PRAGMA user_version`. SQLAlchemy initializes missing tables and defaults without clearing records. Foreign keys and WAL are enabled on every connection. Unknown future schema versions are rejected. Future structural changes require an explicit, reviewed numbered migration and stopped-server backup; `create_all` is not presented as an alteration/migration engine.

```mermaid
erDiagram
    SITES ||--o{ INSPECTIONS : contains
    INSPECTIONS ||--o{ DETECTIONS : preserves
    INSPECTIONS ||--o{ VIOLATIONS : identifies
    DETECTIONS o|--o| VIOLATIONS : supports
    INSPECTIONS ||--o{ REVIEWS : records
    VIOLATIONS ||--o{ CORRECTIVE_ACTIONS : tracks
```

| Table | Key data |
|---|---|
| sites | integer PK, unique name, configured location list, created/updated timestamps |
| settings | singleton PK, validated JSON configuration, update timestamp |
| inspections | UUID PK, unique request key, payload hash, timestamps, saved flag, site FK, historical site/location labels, notes, configuration snapshot, model version/hash, threshold, dimensions, inference milliseconds, safe image names, AI assessment, preserved legacy outcome/finalized fields, derived current_outcome, nullable verification_outcome |
| detections | integer PK, inspection FK/index, original supported class name, confidence, original-coordinate bounding box |
| violations | integer PK, inspection FK/index, optional detection FK, category, AI/Human source, nullable AI confidence, review status, separate resolution status, reviewer/notes, nullable rejection_reason, review/resolution/update timestamps |
| reviews | integer PK, inspection FK/index, reviewer identity text, decision/event text, notes, UTC timestamp |
| corrective_actions | integer PK, violation FK/index, description, nullable enforcement and corrective_option, responsible party, target date, recorded status, resolution evidence, reviewer, UTC timestamp |

Outcome, category, source, review status, and resolution relationships have database checks. Cross-table review consistency is enforced transactionally in the application. There is no public delete endpoint and no silent disposal of rejected findings.

All timestamps are ISO 8601 UTC. UI timestamps use the selected language, Gregorian calendar, and browser timezone; date cohort filters use UTC inspection creation dates. Configuration snapshots include organization, requirements, confidence, inference size, model version/hash, site, and location. Human-created findings have no AI confidence and no detection FK.

## Backup and restore

Stop the server, copy the complete `data` directory, then restart. Restore the directory only with the server stopped and preserve a backup of the current directory first. Keep matching source/model versions with backups. Images are separate files, so a database-only copy is incomplete. No update operation deletes inspection history. Local storage is not encrypted and no automatic retention or backup scheduler is included.

## Additive v1 → v2 migration

`backend/app/migrations.py` creates a SQLite backup next to the database before BEGIN IMMEDIATE, adds five columns, derives current outcomes from existing evidence/reviews, creates an outcome index, checks foreign keys, and commits schema version 2. Original columns and rows are not rewritten. A legacy finalized Inconclusive maps only in the new verification column to Unable to Verify. Re-running startup does not repeat migration. SQLite connections are explicitly closed to avoid Windows file locks.

The migration regression test applies this to a copy of the original project backup and compares every original field across all seven tables, then repeats startup and verifies integrity. See FINAL_MVP_REVIEW_REPORT.md and test-artifacts/preservation-results.json for actual checks.
