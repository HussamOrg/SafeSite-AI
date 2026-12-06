"""Loopback-only disposable browser fixture; never a deployment entry point."""
import os
from pathlib import Path

def create_test_app():
    root=Path(__file__).resolve().parents[1]
    if not (root/'.cloud-package').is_file():raise RuntimeError('Test server requires the isolated build copy.')
    storage=root/'test-data'
    os.environ['SAFESITE_DATA_DIR']=str(storage)
    from backend.app import config
    # Read the original model without copying it into a deployable source package.
    model=Path(os.environ['SAFESITE_TEST_MODEL']).resolve()
    if model.name!='safesite_v1.pt':raise RuntimeError('Expected the known local model.')
    config.MODEL_PATH=model
    from backend.app.main import app
    from backend.app.inference import service
    from starlette.middleware.trustedhost import TrustedHostMiddleware
    from .security import AuthStore,CloudSecurity,password_hash
    for m in app.user_middleware:
        if m.cls is TrustedHostMiddleware:m.kwargs['allowed_hosts']=['localhost']
    users={'owner':password_hash('test-only-long-password-12345'),'professor':password_hash('test-only-different-password-67890')}
    return CloudSecurity(app,AuthStore(storage/'auth',users),'https://localhost:8002',lambda:service.model is not None,'https://example.test/source-not-published')
