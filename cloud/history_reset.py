"""Back up and clear inspection data on the dedicated cloud volume."""
from contextlib import closing
from datetime import datetime, timezone
import os
from pathlib import Path
import sqlite3
import tarfile
import tempfile
from uuid import uuid4

from sqlalchemy import delete

from backend.app.database import CorrectiveAction, Detection, Inspection, Review, Violation

RESET_PATH = '/api/owner/inspection-history'


class HistoryBusy(Exception):
    pass


class PhotoCleanupError(Exception):
    pass


def clear_history(app, inference_lock):
    if not inference_lock.acquire(blocking=False):
        raise HistoryBusy
    try:
        with app.state.mutation_lock:
            data = app.state.data
            # These are dedicated application photo directories. Also include photos
            # left by interrupted or unsaved inspections.
            photos = [path for name in ('uploads', 'annotated') for path in (data / name).iterdir()
                      if path.is_file() and not path.is_symlink() and path.suffix.lower() in ('.jpg', '.jpeg', '.png')]
            backup = backup_history(data, photos)
            with app.state.sessions.begin() as db:
                for table in (CorrectiveAction, Review, Violation, Detection, Inspection):
                    db.execute(delete(table))
            # Keep live files intact until the database transaction has committed.
            try:
                for photo in photos:
                    photo.unlink(missing_ok=True)
            except OSError as error:
                raise PhotoCleanupError from error
            return backup.name
    finally:
        inference_lock.release()


def backup_history(data, photos):
    folder = data / 'private-backups'
    folder.mkdir(mode=0o700, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    target = folder / f'inspection-history-{timestamp}-{uuid4().hex[:8]}.tar.gz'
    with tempfile.TemporaryDirectory(dir=folder) as work:
        work = Path(work)
        database = work / 'safesite.db'
        source = (data / 'database' / 'safesite.db').as_uri() + '?mode=ro'
        with closing(sqlite3.connect(source, uri=True)) as current, closing(sqlite3.connect(database)) as snapshot:
            current.backup(snapshot)
            snapshot.execute('PRAGMA journal_mode=DELETE')
            if snapshot.execute('PRAGMA quick_check').fetchone() != ('ok',):
                raise RuntimeError('Inspection database backup failed validation')
        archive = work / 'backup.tar.gz'
        with archive.open('wb') as output:
            with tarfile.open(fileobj=output, mode='w:gz', compresslevel=1) as tar:
                tar.add(database, 'database/safesite.db')
                for photo in photos:
                    tar.add(photo, photo.relative_to(data).as_posix(), recursive=False)
            output.flush()
            os.fsync(output.fileno())
        archive.replace(target)
        if os.name == 'posix':
            descriptor = os.open(folder, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(descriptor)
            finally:
                os.close(descriptor)
    return target
