"""Fail-closed cloud entry point. Local START_SAFESITE.bat remains unchanged."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from sqlalchemy import text
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import JSONResponse
from .security import AuthStore, CloudSecurity

def create_cloud_app():
    origin=os.environ['SAFESITE_PUBLIC_ORIGIN'].rstrip('/')
    storage=Path(os.environ['SAFESITE_DATA_DIR']).resolve()
    mount=Path(os.environ['RAILWAY_VOLUME_MOUNT_PATH']).resolve()
    if storage!=mount or storage==Path(__file__).resolve().parents[1]/'data':
        raise RuntimeError('Cloud data must use the dedicated persistent volume, never the local data folder.')
    if os.environ.get('SAFESITE_LICENSE_APPROVED') not in ('agpl','enterprise'):
        raise RuntimeError('A documented licensing decision is required before cloud startup.')
    source_url=os.environ.get('SAFESITE_SOURCE_URL','')
    if os.environ['SAFESITE_LICENSE_APPROVED']=='agpl' and (not source_url.startswith('https://') or urlsplit(source_url).username):
        raise RuntimeError('The AGPL deployment needs the approved corresponding-source download URL.')
    users=json.loads(os.environ['SAFESITE_USERS_JSON'])
    store=AuthStore(storage/'auth',users)
    management_only=os.environ.get('SAFESITE_MANAGEMENT_ONLY')=='1'
    hosted=os.environ.get('SAFESITE_INFERENCE_PROVIDER')=='roboflow'
    if hosted:
        management_only=False
        from .roboflow_provider import RoboflowService
        from backend.app import inference
        inference.service=RoboflowService()
    elif not management_only:
        from .model_asset import prepare_model
        model=prepare_model(storage)
        from backend.app import config
        config.MODEL_PATH=model
    # Import only after cloud configuration validation. DATA resolves from the explicit mounted path.
    from backend.app.main import app as core
    from backend.app.inference import service
    if management_only:
        service.load=lambda:None
        service.version='MANUAL-DEMO-NO-AI'
        service.error='AI inference is not included in this academic management demonstration.'
    if core.state.data!=storage:raise RuntimeError('Backend storage configuration mismatch.')
    core.description='Password-protected academic cloud demonstration. Human review is required.'
    async def cloud_error(request,error):
        return JSONResponse({'detail':'The operation could not be completed. Please try again later.'},500)
    core.add_exception_handler(Exception,cloud_error)
    for middleware in core.user_middleware:
        if middleware.cls is TrustedHostMiddleware:middleware.kwargs['allowed_hosts']=[urlsplit(origin).hostname]
    def ready():
        try:
            with core.state.engine.connect() as connection:connection.execute(text('SELECT 1'))
            return management_only or service.model is not None
        except Exception:return False
    return CloudSecurity(core,store,origin,ready,source_url)
