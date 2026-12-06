"""Additive migration: legacy columns and records stay unchanged."""
import sqlite3
from contextlib import closing
from datetime import datetime
from .rules import derive_outcome

def migrate_v1(path):
    with closing(sqlite3.connect(path)) as db:
        if db.execute('PRAGMA user_version').fetchone()[0] != 1:
            return
        backup = path.with_name('safesite-before-v2-' + datetime.now().strftime('%Y%m%d-%H%M%S-%f') + '.sqlite.bak')
        with closing(sqlite3.connect(backup)) as target:
            db.backup(target)
        db.execute('BEGIN IMMEDIATE')
        try:
            for statement in [
                "ALTER TABLE inspections ADD COLUMN current_outcome VARCHAR(40) NOT NULL DEFAULT 'Pending Review'",
                'ALTER TABLE inspections ADD COLUMN verification_outcome VARCHAR(40)',
                'ALTER TABLE violations ADD COLUMN rejection_reason VARCHAR(120)',
                'ALTER TABLE corrective_actions ADD COLUMN enforcement VARCHAR(120)',
                'ALTER TABLE corrective_actions ADD COLUMN corrective_option VARCHAR(120)',
            ]:
                db.execute(statement)
            for identifier, legacy, finalized in db.execute('SELECT id,outcome,finalized FROM inspections').fetchall():
                verification = ('Unable to Verify' if legacy == 'Inconclusive' else legacy) if finalized else None
                statuses = [r[0] for r in db.execute('SELECT review_status FROM violations WHERE inspection_id=?', (identifier,))]
                people = db.execute("SELECT COUNT(*) FROM detections WHERE inspection_id=? AND class_name='Person'", (identifier,)).fetchone()[0]
                db.execute('UPDATE inspections SET current_outcome=?,verification_outcome=? WHERE id=?',
                    (derive_outcome(statuses, people, verification), verification, identifier))
            db.execute('CREATE INDEX ix_inspections_current_outcome ON inspections (current_outcome)')
            db.execute('PRAGMA user_version=2')
            if db.execute('PRAGMA foreign_key_check').fetchall():
                raise RuntimeError('Foreign key check failed during migration')
            db.commit()
        except Exception:
            db.rollback()
            raise
