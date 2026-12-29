"""Dedicated per-browser workspaces for the single-worker Railway app."""
import asyncio
import secrets
import shutil
from contextlib import closing, suppress
from urllib.parse import urlsplit
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import JSONResponse, RedirectResponse
from .security import digest

COOKIE = '__Host-ss-demo'
DAY = 86400

class Visitors:
    def __init__(self, store, root, origin, factory):
        self.store, self.root, self.factory = store, root, factory
        self.host = urlsplit(origin).hostname
        self.apps = {}
        self.busy = False
        root.mkdir(exist_ok=True)
        with closing(store.connect()) as db:
            db.execute('CREATE TABLE IF NOT EXISTS visitors (id TEXT PRIMARY KEY, csrf TEXT, expires REAL)')
        self.clean()

    def clean(self):
        with closing(self.store.connect()) as db:
            for (key,) in db.execute('SELECT id FROM visitors WHERE expires<=?',(self.store.clock(),)).fetchall():
                if key in self.apps and self.apps[key][1]:
                    continue
                if key in self.apps:
                    self.apps.pop(key)[0].state.engine.dispose()
                path = self.root / key
                if path.exists():
                    try:
                        shutil.rmtree(path)
                    except OSError:
                        continue
                db.execute('DELETE FROM visitors WHERE id=?',(key,))
            db.commit()

    async def sweep(self):
        while True:
            await asyncio.sleep(60)
            self.clean()

    async def lifespan(self, app, scope, receive, send):
        task = asyncio.create_task(self.sweep())
        try:
            await app(scope,receive,send)
        finally:
            task.cancel()
            with suppress(asyncio.Cancelled):
                await task
            for app, _ in self.apps.values():
                app.state.engine.dispose()
            self.apps.clear()

    def identify(self, request):
        token = request.cookies.get(COOKIE,'')
        now = self.store.clock()
        key = digest(token)
        with closing(self.store.connect()) as db:
            row = db.execute('SELECT csrf FROM visitors WHERE id=? AND expires>?',(key,now)).fetchone()
            if row:
                request.scope['visitor_id'] = key
                return {'username':'visitor','csrf':row[0]}
            if request.url.path!='/' or request.method!='GET':
                return None
            self.clean()
            if db.execute('SELECT count(*) FROM visitors').fetchone()[0]>=200 or not self.store.allow('new-demo',30,60):
                return JSONResponse({'detail':'Demo busy. Please try later.'},429)
            token=secrets.token_urlsafe(32)
            db.execute('INSERT INTO visitors VALUES(?,?,?)',(digest(token),secrets.token_urlsafe(32),now+DAY))
            db.commit()
        response=RedirectResponse('/',303)
        response.set_cookie(COOKIE,token,max_age=DAY,secure=True,httponly=True,samesite='lax',path='/')
        return response

    async def dispatch(self, scope, receive, send):
        key=scope['visitor_id']
        # Check the normalized route after stripping trailing slashes.
        analyze=scope['method']=='POST' and scope['path'].rstrip('/')=='/api/inspections/analyze'
        if analyze:
            if self.busy:
                return await JSONResponse({'detail':'Analysis busy. Please retry.'},503)(scope,receive,send)
            if not self.store.allow('demo:'+key,5,DAY) or not self.store.allow('demo-total',100,DAY):
                return await JSONResponse({'detail':'Demo upload limit reached. / تم بلوغ حد الرفع التجريبي.'},429)(scope,receive,send)
        if key not in self.apps:
            if len(self.apps)>=6:
                idle=next((k for k,v in self.apps.items() if not v[1]),None)
                if idle is None:
                    return await JSONResponse({'detail':'Demo busy.'},503)(scope,receive,send)
                self.apps.pop(idle)[0].state.engine.dispose()
            app=self.factory(self.root/key)
            for layer in app.user_middleware:
                if layer.cls is TrustedHostMiddleware:
                    layer.kwargs['allowed_hosts']=[self.host]
            self.apps[key]=[app,0]
        entry=self.apps[key]
        entry[1]+=1
        if analyze:
            self.busy=True
        try:
            await entry[0](scope,receive,send)
        finally:
            entry[1]-=1
            if analyze:
                self.busy=False
