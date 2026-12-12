import csv

import hashlib

import io

import json

import logging
import os
import shutil

import threading

import uuid

import warnings

from contextlib import asynccontextmanager

from datetime import date

from pathlib import Path

from typing import Literal



from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request, Query

from fastapi.responses import FileResponse, JSONResponse, Response, HTMLResponse

from fastapi.staticfiles import StaticFiles

from starlette.middleware.trustedhost import TrustedHostMiddleware

from sqlalchemy import select, or_, func

from PIL import Image, ImageOps, UnidentifiedImageError
from PIL.Image import open as open_image



from .config import ROOT, DATA, MAX_UPLOAD, MAX_PIXELS, MAX_DIMENSION

from .database import initialize, Setting, Site, Inspection, Detection, Violation, Review, CorrectiveAction, now

from .schemas import (SettingsInput, FindingDecision, FinalReview, ManualFinding, ActionInput, InspectionOutput, ViolationOutput, InspectionPage, ViolationPage, SettingsOutput, MetricsOutput)

from .rules import assess, category_for, required, validate_review, refresh_outcome

from .inference import service, annotate

from .reporting import inspection_dict, violation_dict, date_query, metrics



logger = logging.getLogger('safesite')



def create_app(data_dir=None, inference=None):

    data = Path(data_dir or DATA).resolve()

    ai = inference or service

    mutation_lock = threading.RLock()

    engine, sessions = initialize(data)



    @asynccontextmanager

    async def lifespan(app):

        ai.load()

        yield

        engine.dispose()



    app = FastAPI(title='SafeSite AI', version='1.0.0', lifespan=lifespan, docs_url=None, redoc_url=None,

                  description='Local academic safety decision support. Reviewer identification is not authentication.')

    app.state.sessions = sessions

    app.state.engine = engine

    app.state.data = data
    app.state.mutation_lock = mutation_lock

    app.add_middleware(TrustedHostMiddleware, allowed_hosts=['127.0.0.1', 'localhost', 'testserver'])



    @app.middleware('http')

    async def local_security(request: Request, call_next):

        origin = request.headers.get('origin')

        allowed = {f'http://{request.headers.get("host", "")}', f'https://{request.headers.get("host", "")}'}

        if origin and origin not in allowed:

            return JSONResponse({'detail': 'Cross-origin access is not allowed.'}, status_code=403)

        if request.headers.get('sec-fetch-site') == 'cross-site':

            return JSONResponse({'detail': 'Cross-site access is not allowed.'}, status_code=403)

        if request.method in ('POST', 'PUT', 'PATCH'):

            try:

                length = int(request.headers.get('content-length', 0))

            except ValueError:

                return JSONResponse({'detail': 'Invalid content length.'}, status_code=400)

            if length > MAX_UPLOAD + 128 * 1024:

                return JSONResponse({'detail': 'Upload exceeds the 10 MB limit.'}, status_code=413)

        response = await call_next(request)

        response.headers['X-Content-Type-Options'] = 'nosniff'

        response.headers['Referrer-Policy'] = 'no-referrer'

        response.headers['X-Frame-Options'] = 'DENY'

        response.headers['Content-Security-Policy'] = "default-src 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"

        if request.url.path.startswith('/api/'):

            response.headers['Cache-Control'] = 'no-store'

        return response



    @app.exception_handler(Exception)

    async def internal_error(request, error):

        logger.exception('Unhandled request error', exc_info=error)

        return JSONResponse({'detail': 'The operation could not be completed. Check the local server log and try again.'}, status_code=500)



    def get_inspection(db, identifier, saved=False):

        obj = db.get(Inspection, identifier)

        if obj is None or (saved and not obj.saved):

            raise HTTPException(404, 'Inspection not found.')

        return obj



    def get_violation(db, identifier):

        obj = db.get(Violation, identifier)

        if not obj:

            raise HTTPException(404, 'Finding not found.')

        inspection = get_inspection(db, obj.inspection_id, saved=True)

        return obj, inspection



    def dates(start, end):

        if start and end and start > end:

            raise HTTPException(422, 'Start date must not be after end date.')



    @app.get('/api/health', tags=['Health'])

    def health():

        with sessions() as db:

            db.execute(select(Setting.id)).first()

        return {'application': 'SafeSite AI', 'status': 'ok', 'database': 'ok', 'model_ready': ai.model is not None}



    @app.get('/api/model', tags=['Health'])

    def model():

        return {'ready': ai.model is not None, 'version': ai.version, 'sha256': ai.sha256, 'device': 'cpu', 'error': ai.error,

                'supported_classes': ['Person', 'Hardhat', 'NO-Hardhat', 'Safety Vest', 'NO-Safety Vest']}



    @app.get('/api/settings', tags=['Settings'], response_model=SettingsOutput)

    def settings():

        with sessions() as db:

            site = db.get(Site, 1)

            return {**db.get(Setting, 1).values, 'site_name': site.name, 'locations': site.locations, 'site_id': site.id,

                    'model_version': ai.version, 'model_ready': ai.model is not None, 'model_sha256': ai.sha256}



    @app.put('/api/settings', tags=['Settings'], response_model=SettingsOutput)

    def update_settings(body: SettingsInput):

        with mutation_lock, sessions.begin() as db:

            db.get(Setting, 1).values = body.model_dump(exclude={'site_name', 'locations'})

            site = db.get(Site, 1)

            site.name, site.locations = body.site_name, body.locations

        return settings()



    @app.post('/api/inspections/analyze', status_code=201, tags=['Inspections'], response_model=InspectionOutput)

    def analyze(file: UploadFile = File(...), site_id: int = Form(1), location: str = Form(..., min_length=1, max_length=120),

                notes: str = Form('', max_length=3000), request_key: str = Form(..., min_length=8, max_length=80)):

        if Path(file.filename or '').suffix.lower() not in ('.jpg', '.jpeg', '.png'):

            raise HTTPException(415, 'Use a JPG, JPEG, or PNG photograph.')

        raw = file.file.read(MAX_UPLOAD + 1)

        file.file.close()

        if len(raw) > MAX_UPLOAD:

            raise HTTPException(413, 'Maximum upload size is 10 MB.')

        fingerprint = hashlib.sha256(raw + json.dumps([site_id, location, notes]).encode()).hexdigest()

        with sessions() as db:

            existing = db.scalar(select(Inspection).where(Inspection.request_key == request_key))

            if existing:

                if existing.request_hash != fingerprint:

                    raise HTTPException(409, 'This submission key was used for another upload.')

                return inspection_dict(existing, True)

        if not ai.lock.acquire(blocking=False):

            raise HTTPException(409, 'Another inspection is being analyzed. Please wait and retry.')

        paths = []

        image = annotated = None

        try:

            reserve_mib = int(os.environ.get('SAFESITE_MIN_FREE_MIB', '0'))
            if reserve_mib and shutil.disk_usage(data).free < reserve_mib * 1024 * 1024:
                raise HTTPException(507, 'Storage is nearly full. No inspection was saved.')
            with warnings.catch_warnings():

                warnings.simplefilter('error', Image.DecompressionBombWarning)

                try:

                    # Keep Pillow's native decoder: Ultralytics patches Image.open with an
                    # optional HEIF loader that can turn invalid uploads into import errors.
                    source = open_image(io.BytesIO(raw))

                    if source.format not in ('JPEG', 'PNG'):

                        raise HTTPException(415, 'Image content must be JPEG or PNG.')

                    if source.width * source.height > MAX_PIXELS or max(source.size) > MAX_DIMENSION:

                        raise HTTPException(413, 'Image exceeds 16 megapixels or 8192 pixels per side.')

                    source.load()

                    image = ImageOps.exif_transpose(source).convert('RGB')

                    source.close()

                except (UnidentifiedImageError, OSError, Image.DecompressionBombError, Image.DecompressionBombWarning):

                    raise HTTPException(415, 'The image is invalid, damaged, or too large.')

            with sessions() as db:

                site = db.get(Site, site_id)

                if not site or location not in site.locations:

                    raise HTTPException(422, 'Choose a configured site and location.')

                config = dict(db.get(Setting, 1).values)

                config.update(site_name=site.name, location=location, model_version=ai.version, model_sha256=ai.sha256)

                site_name = site.name

            try:

                detections, elapsed = ai.predict(image, config['confidence'], config['image_size'])

            except Exception:

                logger.exception('Inference failed')

                raise HTTPException(503, 'AI analysis failed. Check model readiness and retry. No inspection was saved.')

            identifier = str(uuid.uuid4())

            original_name, annotated_name = f'{identifier}.jpg', f'{identifier}.jpg'

            paths = [data / 'uploads' / original_name, data / 'annotated' / annotated_name]

            image.save(paths[0], quality=95)

            annotated = annotate(image, detections)

            annotated.save(paths[1], quality=95)

            outcome, assessment = assess(detections, config)

            with mutation_lock, sessions.begin() as db:

                item = Inspection(id=identifier, request_key=request_key, request_hash=fingerprint, site_id=site_id, site_name=site_name,

                                  location=location, notes=notes, config=config, model_version=ai.version, model_sha256=ai.sha256,

                                  confidence=config['confidence'], inference_ms=elapsed, width=image.width, height=image.height,

                                  original=original_name, annotated=annotated_name, ai_assessment=assessment, outcome='Inconclusive' if outcome == 'Unable to Verify' else 'Pending Review', current_outcome=outcome)

                db.add(item)

                db.flush()

                for d in detections:

                    detection = Detection(inspection_id=identifier, **d)

                    db.add(detection)

                    db.flush()

                    category = category_for(d['class_name'])

                    if category and required(category, config):

                        db.add(Violation(inspection_id=identifier, detection_id=detection.id, category=category, confidence=d['confidence']))

                db.flush()

                result = inspection_dict(item, True)

            paths = []

            return result

        finally:

            for path in paths:

                path.unlink(missing_ok=True)

            if image:

                image.close()

            if annotated:

                annotated.close()

            ai.lock.release()



    @app.post('/api/inspections/{identifier}/save', tags=['Inspections'], response_model=InspectionOutput)

    def save_inspection(identifier: str):

        with mutation_lock, sessions.begin() as db:

            item = get_inspection(db, identifier)

            item.saved = True

            db.flush()

            return inspection_dict(item, True)



    @app.get('/api/inspections', tags=['Inspections'], response_model=InspectionPage)

    def history(q: str = Query('', max_length=120), status: str = '', start: date | None = None, end: date | None = None,

                page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=50)):

        dates(start, end)

        with sessions() as db:

            query = date_query(select(Inspection).where(Inspection.saved.is_(True)), start, end)

            if q:

                term = q.removeprefix('INS-').lower()

                query = query.where(or_(Inspection.id.contains(term, autoescape=True), Inspection.site_name.icontains(q, autoescape=True), Inspection.location.icontains(q, autoescape=True), Inspection.notes.icontains(q, autoescape=True)))

            if status == 'Awaiting review':

                query = query.where(Inspection.id.in_(select(Violation.inspection_id).where(Violation.review_status == 'Pending Review')))

            elif status:

                query = query.where(Inspection.current_outcome == status)

            count = db.scalar(select(func.count()).select_from(query.subquery()))

            items = db.scalars(query.order_by(Inspection.created_at.desc()).offset((page - 1) * page_size).limit(page_size)).all()

            return {'items': [inspection_dict(i) for i in items], 'total': count, 'page': page, 'page_size': page_size}



    @app.get('/api/inspections/{identifier}', tags=['Inspections'], response_model=InspectionOutput)

    def detail(identifier: str):

        with sessions() as db:

            return inspection_dict(get_inspection(db, identifier), True)



    @app.get('/api/images/{identifier}/{kind}', tags=['Images'])

    def get_image(identifier: str, kind: Literal['original', 'annotated']):

        with sessions() as db:

            item = get_inspection(db, identifier)

            folder = data / ('uploads' if kind == 'original' else 'annotated')

            path = (folder / getattr(item, kind)).resolve()

            if path.parent != folder.resolve() or not path.is_file():

                raise HTTPException(404, 'Photograph not found.')

            return FileResponse(path, media_type='image/jpeg')



    @app.post('/api/inspections/{identifier}/reviews', tags=['Reviews'], response_model=InspectionOutput)

    def finalize(identifier: str, body: FinalReview):

        with mutation_lock, sessions.begin() as db:

            item = get_inspection(db, identifier, True)

            try:

                validate_review(body.outcome, item.violations)

            except ValueError as error:

                raise HTTPException(409, str(error))

            item.verification_outcome, item.finalized = body.outcome, True

            refresh_outcome(item)

            db.add(Review(inspection_id=identifier, reviewer=body.reviewer, decision='Full photograph: ' + body.outcome, notes=' — '.join(x for x in [body.reason, body.notes] if x)))

            db.flush()

            db.expire(item, ['reviews'])

            return inspection_dict(item, True)



    @app.post('/api/inspections/{identifier}/manual-findings', status_code=201, tags=['Reviews'], response_model=ViolationOutput)

    def manual(identifier: str, body: ManualFinding):

        with mutation_lock, sessions.begin() as db:

            item = get_inspection(db, identifier, True)

            if not required(body.category, item.config):

                raise HTTPException(409, 'This PPE category was not required in this inspection configuration.')

            v = Violation(inspection_id=identifier, category=body.category, source='Human', review_status='Confirmed', resolution_status='Open',

                          reviewer=body.reviewer, notes=body.notes, reviewed_at=now())

            db.add(v)

            db.add(Review(inspection_id=identifier, reviewer=body.reviewer, decision=f'Manual {body.category} violation', notes=body.notes))

            db.flush()

            db.expire(item, ['violations'])

            refresh_outcome(item)

            return violation_dict(v, item)



    @app.get('/api/violations', tags=['Violations'], response_model=ViolationPage)

    def violations(q: str = Query('', max_length=120), status: str = '', category: str = '', start: date | None = None, end: date | None = None,

                   page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=50)):

        dates(start, end)

        with sessions() as db:

            query = date_query(select(Violation, Inspection).join(Inspection, Violation.inspection_id == Inspection.id).where(Inspection.saved.is_(True)), start, end)

            if category:

                query = query.where(Violation.category == category)

            if status == 'Unresolved':

                query = query.where(Violation.review_status == 'Confirmed', Violation.resolution_status != 'Resolved')

            elif status:

                query = query.where(Violation.resolution_status == status) if status in ('Open', 'In Progress', 'Resolved') else query.where(Violation.review_status == status)

            if q:

                query = query.where(or_(Inspection.site_name.icontains(q, autoescape=True), Inspection.location.icontains(q, autoescape=True), Violation.notes.icontains(q, autoescape=True), Violation.id == (int(q.removeprefix('VIO-')) if q.removeprefix('VIO-').isdigit() else -1)))

            count = db.scalar(select(func.count()).select_from(query.subquery()))

            rows = db.execute(query.order_by(Violation.id.desc()).offset((page - 1) * page_size).limit(page_size)).all()

            return {'items': [violation_dict(v, i) for v, i in rows], 'total': count, 'page': page, 'page_size': page_size}



    @app.get('/api/violations/{identifier}', tags=['Violations'], response_model=ViolationOutput)

    def violation_detail(identifier: int):

        with sessions() as db:

            v, i = get_violation(db, identifier)

            return violation_dict(v, i)



    @app.post('/api/violations/{identifier}/review', tags=['Reviews'], response_model=ViolationOutput)

    def review_finding(identifier: int, body: FindingDecision):

        with mutation_lock, sessions.begin() as db:

            v, i = get_violation(db, identifier)

            if v.review_status != 'Pending Review':

                raise HTTPException(409, 'This finding has already been reviewed; its original decision is preserved.')

            v.review_status, v.reviewer, v.notes, v.reviewed_at = body.status, body.reviewer, body.notes, now()

            v.resolution_status = 'Open' if body.status == 'Confirmed' else None

            v.rejection_reason = body.reason if body.status == 'Rejected' else None

            refresh_outcome(i)

            db.add(Review(inspection_id=i.id, reviewer=body.reviewer, decision=f'{body.status} VIO-{v.id:05}', notes=' — '.join(x for x in [v.rejection_reason, body.notes] if x)))

            db.flush()

            return violation_dict(v, i)



    @app.post('/api/violations/{identifier}/actions', status_code=201, tags=['Corrective actions'], response_model=ViolationOutput)

    def action(identifier: int, body: ActionInput):

        with mutation_lock, sessions.begin() as db:

            v, i = get_violation(db, identifier)

            if v.review_status != 'Confirmed':

                raise HTTPException(409, 'Only confirmed violations may have corrective actions.')

            if v.resolution_status == 'Resolved':

                raise HTTPException(409, 'This violation is already resolved; its completed history is preserved.')

            entry = CorrectiveAction(violation_id=v.id, description=body.description or body.corrective_option, responsible=body.responsible,

                                     enforcement=body.enforcement, corrective_option=body.corrective_option,

                                     target_date=body.target_date.isoformat() if body.target_date else None, status=body.status,

                                     resolution_notes=body.resolution_notes, reviewer=body.reviewer)

            db.add(entry)

            v.resolution_status = body.status

            if body.status == 'Resolved':

                v.resolved_at = now()

            db.add(Review(inspection_id=i.id, reviewer=body.reviewer, decision=f'VIO-{v.id:05}: {body.status}', notes=body.notes))

            db.flush()

            db.expire(v, ['actions'])

            return violation_dict(v, i)



    @app.get('/api/dashboard', tags=['Reports'], response_model=MetricsOutput)

    @app.get('/api/reports', tags=['Reports'], response_model=MetricsOutput)

    def report(start: date | None = None, end: date | None = None, group: Literal['day', 'week', 'month'] = 'day'):

        dates(start, end)

        with sessions() as db:

            return metrics(db, start, end, group)



    @app.get('/api/reports/export.csv', tags=['Reports'])

    def export(kind: Literal['inspections', 'violations'] = 'inspections', lang: Literal['en', 'ar'] = 'en', start: date | None = None, end: date | None = None):

        dates(start, end)

        def safe(value):

            text = '' if value is None else str(value)

            return "'" + text if text.lstrip().startswith(('=', '+', '-', '@')) or text.startswith(('\t', '\r', '\n')) else text

        from .localization import translator
        tr = translator(lang)
        output = io.StringIO(newline='')

        writer = csv.writer(output)

        with sessions() as db:

            rows = db.scalars(date_query(select(Inspection).where(Inspection.saved.is_(True)).order_by(Inspection.created_at), start, end)).all()

            if kind == 'inspections':

                writer.writerow([tr(x) for x in ['Inspection ID', 'Created UTC', 'Site', 'Location', 'Outcome', 'Full photograph verified', 'Person detections (not workers)', 'Confirmed findings', 'Pending findings', 'Notes']])

                for i in rows:

                    writer.writerow([safe(x) for x in [i.id, i.created_at, i.site_name, i.location, tr(i.current_outcome), tr('Yes' if i.verification_outcome else 'No'), sum(d.class_name == 'Person' for d in i.detections), sum(v.review_status == 'Confirmed' for v in i.violations), sum(v.review_status == 'Pending Review' for v in i.violations), i.notes]])

            else:

                writer.writerow([tr(x) for x in ['Violation ID', 'Inspection ID', 'Created UTC', 'Site', 'Location', 'Category', 'Source', 'AI confidence', 'Review status', 'Resolution status', 'Reviewer', 'Notes', 'Responsible', 'Target date', 'Resolution notes', 'Rejection reason', 'Enforcement action', 'Corrective action']])

                for i in rows:

                    for v in i.violations:

                        latest = v.actions[-1] if v.actions else None

                        writer.writerow([safe(x) for x in [v.id, i.id, v.created_at, i.site_name, i.location, tr('Missing ' + v.category), tr(v.source), v.confidence, tr(v.review_status), tr(v.resolution_status), v.reviewer, v.notes, latest.responsible if latest else '', latest.target_date if latest else '', latest.resolution_notes if latest else '', tr(v.rejection_reason), tr(latest.enforcement) if latest else '', tr(latest.corrective_option) if latest else '']])

        return Response('\ufeff' + output.getvalue(), media_type='text/csv', headers={'Content-Disposition': f'attachment; filename="safesite-{kind}.csv"'})



    dist = ROOT / 'frontend' / 'dist'

    if (dist / 'assets').is_dir():

        app.mount('/assets', StaticFiles(directory=dist / 'assets'), name='assets')

    if (dist / 'api-docs').is_dir():

        app.mount('/api-docs', StaticFiles(directory=dist / 'api-docs'), name='api-docs')



    @app.get('/docs', include_in_schema=False, response_class=HTMLResponse)

    def documentation():

        return '''<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>SafeSite AI API</title><link rel="icon" href="/favicon.svg"><link rel="stylesheet" href="/api-docs/swagger-ui.css"></head><body><div id="swagger-ui"></div><script src="/api-docs/swagger-ui-bundle.js"></script><script src="/api-docs/init.js"></script></body></html>'''



    @app.get('/', include_in_schema=False)

    def frontend():

        if not (dist / 'index.html').is_file():

            raise HTTPException(503, 'Frontend build is missing. Run the documented production build.')

        return FileResponse(dist / 'index.html', headers={'Cache-Control': 'no-cache'})



    @app.get('/favicon.svg', include_in_schema=False)

    def favicon():

        return FileResponse(dist / 'favicon.svg', media_type='image/svg+xml')



    return app



app = create_app()

