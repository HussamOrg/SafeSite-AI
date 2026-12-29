"""Fail-closed cloud entry point. Local START_SAFESITE.bat remains unchanged."""
import json
import os
from pathlib import Path
from urllib.parse import urlsplit
from sqlalchemy import text
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import JSONResponse
from .security import AuthStore, CloudSecurity
from .history_reset import clear_history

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
    store=AuthStore(storage/'auth',users,invite_hash=os.environ.get('SAFESITE_INVITE_SHA256',''),
                    invite_until=int(os.environ.get('SAFESITE_INVITE_UNTIL','0')))
    from .model_asset import prepare_model
    from backend.app import config
    config.MODEL_PATH=prepare_model(storage)
    # Import only after cloud configuration validation. DATA resolves from the explicit mounted path.
    from backend.app.main import app as core
    from backend.app.inference import service
    service.version='SafeSite V1 · YOLO11n'
    if core.state.data!=storage:raise RuntimeError('Backend storage configuration mismatch.')
    core.description='Private academic demonstration using SafeSite V1 on CPU. Human review is required.'
    async def cloud_error(request,error):
        return JSONResponse({'detail':'The operation could not be completed. Please try again later.'},500)
    core.add_exception_handler(Exception,cloud_error)
    for middleware in core.user_middleware:
        if middleware.cls is TrustedHostMiddleware:middleware.kwargs['allowed_hosts']=[urlsplit(origin).hostname]
    def ready():
        try:
            with core.state.engine.connect() as connection:connection.execute(text('SELECT 1'))
            return service.model is not None
        except Exception:return False
    secured = CloudSecurity(core,store,origin,ready,source_url,
                         reset_history=lambda:clear_history(core,service.lock))

    if os.getenv('SAFESITE_PUBLIC_DEMO')=='1':
        from .visitors import Visitors
        from backend.app.main import create_app
        secured.visitors=Visitors(store,storage/'demo-visitors',origin,lambda folder:create_app(folder,service))
    return secured
