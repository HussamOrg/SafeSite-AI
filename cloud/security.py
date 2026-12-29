"""Single-replica demo authentication. Secrets stay server-side; SQLite lives on the volume."""
import hashlib
import hmac
import json
import logging
import os
import re
import secrets
import sqlite3
import time
from contextlib import closing
from pathlib import Path
from urllib.parse import urlsplit

from starlette.concurrency import run_in_threadpool
from starlette.requests import Request
from starlette.responses import FileResponse, JSONResponse, RedirectResponse
from .history_reset import HistoryBusy, PhotoCleanupError, RESET_PATH

COOKIE = '__Host-safesite-session'
ASSETS = Path(__file__).parent / 'web'
MAX_BODY = 10 * 1024 * 1024 + 128 * 1024
logger = logging.getLogger(__name__)

def password_hash(password, salt=None):
    if not 16 <= len(password) <= 256:
        raise ValueError('Use a password between 16 and 256 characters.')
    salt = salt or secrets.token_hex(16)
    digest = hashlib.scrypt(password.encode(), salt=bytes.fromhex(salt), n=32768, r=8, p=1, maxmem=64*1024*1024).hex()
    return f'scrypt$32768$8$1${salt}${digest}'

def valid_hash(value):
    try:
        algorithm,n,r,p,salt,digest = value.split('$')
        return (algorithm,n,r,p)==('scrypt','32768','8','1') and len(bytes.fromhex(salt))==16 and len(bytes.fromhex(digest))==64
    except (ValueError,AttributeError):
        return False

def password_matches(password, encoded):
    if not isinstance(password,str) or not 16<=len(password)<=256 or not valid_hash(encoded):
        return False
    try:
        return hmac.compare_digest(password_hash(password, encoded.split('$')[4]), encoded)
    except UnicodeError:
        return False

def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()

class AuthStore:
    def __init__(self, folder, users, clock=time.time, *, invite_hash='', invite_until=0):
        if set(users)!= {'owner','professor'} or not all(valid_hash(v) for v in users.values()) or len(set(users.values()))!=2:
            raise ValueError('Two distinct valid owner/professor password hashes are required.')
        self.users, self.clock = users, clock
        if invite_hash and not re.fullmatch(r'[0-9a-f]{64}',invite_hash):
            raise ValueError('Invalid invitation digest.')
        self.invite_hash,self.invite_until=invite_hash,invite_until
        folder=Path(folder);folder.mkdir(parents=True,exist_ok=True)
        self.path=folder/'cloud-auth.db'
        with closing(self.connect()) as db:
            db.executescript('CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, username TEXT NOT NULL, csrf TEXT NOT NULL, credential TEXT NOT NULL, expires REAL NOT NULL); CREATE TABLE IF NOT EXISTS limits (key TEXT PRIMARY KEY, count INTEGER NOT NULL, expires REAL NOT NULL);')
        self.dummy=password_hash(secrets.token_urlsafe(32))

    def connect(self):
        db=sqlite3.connect(self.path,timeout=10);db.row_factory=sqlite3.Row
        return db

    def allow(self,key,maximum,window):
        now=self.clock();key=digest(key)
        with closing(self.connect()) as db:
            db.execute('BEGIN IMMEDIATE')
            db.execute('DELETE FROM limits WHERE expires<=?',(now,))
            row=db.execute('SELECT count FROM limits WHERE key=?',(key,)).fetchone()
            allowed=not row or row['count']<maximum
            if not row:db.execute('INSERT INTO limits VALUES(?,1,?)',(key,now+window))
            elif allowed:db.execute('UPDATE limits SET count=count+1 WHERE key=?',(key,))
            db.commit()
        return allowed

    def credential(self,username):
        if username=='academic guest':
            return self.invite_hash if self.clock()<self.invite_until else ''
        return digest(self.users[username]) if username in self.users else ''

    def issue(self,username):
        token,csrf=secrets.token_urlsafe(32),secrets.token_urlsafe(32);now=self.clock()
        expires=min(now+8*3600,self.invite_until) if username=='academic guest' else now+8*3600
        with closing(self.connect()) as db:
            db.execute('DELETE FROM sessions WHERE expires<=?',(now,))
            # Bound storage and concurrent sessions per credential.
            db.execute('DELETE FROM sessions WHERE username=? AND token NOT IN (SELECT token FROM sessions WHERE username=? ORDER BY expires DESC LIMIT 9)',(username,username))
            db.execute('INSERT INTO sessions VALUES(?,?,?,?,?)',(digest(token),username,csrf,self.credential(username),expires));db.commit()
        return token,csrf

    def lookup(self,token):
        if not token or len(token)>100:return None
        with closing(self.connect()) as db:
            row=db.execute('SELECT * FROM sessions WHERE token=? AND expires>?',(digest(token),self.clock())).fetchone()
        if row:
            credential=self.credential(row['username'])
            if credential and hmac.compare_digest(row['credential'],credential):return dict(row)
        return None

    def revoke(self,token):
        with closing(self.connect()) as db:
            db.execute('DELETE FROM sessions WHERE token=?',(digest(token),));db.commit()

class CloudSecurity:
    def __init__(self,app,store,origin,ready=lambda:True,source_url='',*,reset_history=None):
        parsed=urlsplit(origin)
        if parsed.scheme!='https' or not parsed.hostname or parsed.path not in ('','/') or parsed.query or parsed.fragment or parsed.username:
            raise ValueError('SAFESITE_PUBLIC_ORIGIN must be a single HTTPS origin.')
        self.app,self.store,self.origin,self.host,self.ready=app,store,origin.rstrip('/'),parsed.netloc,ready
        self.source_url=source_url
        self.reset_history=reset_history

    visitors = None

    async def __call__(self,scope,receive,send):
        if scope['type']=='lifespan' and self.visitors:
            return await self.visitors.lifespan(self.app,scope,receive,send)
        if scope['type']=='lifespan':return await self.app(scope,receive,send)
        if scope['type']!='http':
            await send({'type':'websocket.close','code':1008});return
        request=Request(scope,receive)
        async def secure_send(message):
            if message['type']=='http.response.start':
                headers=[(k,v) for k,v in message.get('headers',[]) if k.lower() not in {b'cache-control',b'content-security-policy',b'strict-transport-security',b'x-frame-options',b'x-content-type-options',b'referrer-policy',b'permissions-policy'}]
                headers.extend([(b'cache-control',b'no-store'),(b'x-content-type-options',b'nosniff'),(b'x-frame-options',b'DENY'),(b'referrer-policy',b'no-referrer'),(b'strict-transport-security',b'max-age=31536000'),(b'permissions-policy',b'camera=(), microphone=(), geolocation=()'),(b'content-security-policy',b"default-src 'self'; img-src 'self' blob: data:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")])
                message={**message,'headers':headers}
            await send(message)
        response=await self.handle(request)
        if response is not None:return await response(scope,receive,secure_send)
        target = self.visitors.dispatch if 'visitor_id' in scope else self.app
        # The cloud layer has validated safe top-level navigation. Do not let
        # the reused local-only middleware reject shared inspection links.
        if request.method in ('GET','HEAD') and request.headers.get('sec-fetch-mode')=='navigate' and request.headers.get('sec-fetch-dest')=='document':
            scope={**scope,'headers':[(k,v) for k,v in scope['headers'] if k.lower()!=b'sec-fetch-site']}
        # Authenticated bodies are bounded even when Content-Length is absent or false.
        if request.method in ('POST','PUT','PATCH','DELETE'):
            try:
                declared=int(request.headers.get('content-length','0'))
                if declared<0 or declared>MAX_BODY:return await JSONResponse({'detail':'Upload exceeds the 10 MB limit.'},413)(scope,receive,secure_send)
                body=bytearray()
                async for chunk in request.stream():
                    body.extend(chunk)
                    if len(body)>MAX_BODY:return await JSONResponse({'detail':'Upload exceeds the 10 MB limit.'},413)(scope,receive,secure_send)
            except ValueError:return await JSONResponse({'detail':'Invalid content length.'},400)(scope,receive,secure_send)
            delivered=False
            async def replay():
                nonlocal delivered
                if not delivered:delivered=True;return {'type':'http.request','body':bytes(body),'more_body':False}
                return await receive()
            return await target(scope,replay,secure_send)
        return await target(scope,receive,secure_send)

    async def handle(self,request):
        path=request.url.path
        # Minimal readiness is safe without a cookie and works with Railway's internal healthcheck host.
        if path=='/healthz' and request.method in ('GET','HEAD'):
            ready=self.ready();return JSONResponse({'status':'ok' if ready else 'starting'},200 if ready else 503)
        if request.headers.get('host','').lower()!=self.host.lower():return JSONResponse({'detail':'Invalid host.'},400)
        origin=request.headers.get('origin')
        navigation=request.method in ('GET','HEAD') and request.headers.get('sec-fetch-mode')=='navigate' and request.headers.get('sec-fetch-dest')=='document'
        if (origin and origin!=self.origin) or (request.headers.get('sec-fetch-site')=='cross-site' and not navigation):return JSONResponse({'detail':'Cross-origin access is not allowed.'},403)
        # Edge terminates TLS. Never trust a user-supplied forwarded host or client IP for authorization.
        if request.scope['scheme']!='https' and request.headers.get('x-forwarded-proto')!='https':
            return RedirectResponse(self.origin+('/invite' if path=='/invite' else '/'),307)
        if path in ('/invite','/auth/invite.js') and request.method=='GET':
            return FileResponse(ASSETS/('invite.html' if path=='/invite' else 'invite.js'))
        if path=='/auth/invite' and request.method=='POST':
            if origin!=self.origin or request.headers.get('x-safesite-invite')!='1':
                return JSONResponse({'detail':'Invalid invitation request.'},403)
            if not self.store.allow('invite:global',60,900):
                return JSONResponse({'detail':'Try again later.'},429,headers={'Retry-After':'900'})
            body=bytearray()
            async for chunk in request.stream():
                if len(body)+len(chunk)>128:return JSONResponse({'detail':'Invalid invitation.'},400)
                body.extend(chunk)
            secret=self.store.credential('academic guest')
            if not secret or not hmac.compare_digest(hashlib.sha256(body).hexdigest(),secret):
                return JSONResponse({'detail':'Invalid or expired invitation.'},401)
            existing=self.store.lookup(request.cookies.get(COOKIE))
            if existing:return JSONResponse({'ok':True})
            token,_=self.store.issue('academic guest')
            response=JSONResponse({'ok':True})
            response.set_cookie(COOKIE,token,max_age=8*3600,secure=True,httponly=True,samesite='strict',path='/')
            return response
        if path in ('/login','/auth/login.js','/auth/login.css') and request.method=='GET':
            return FileResponse(ASSETS/{'/login':'login.html','/auth/login.js':'login.js','/auth/login.css':'login.css'}[path])
        if path=='/auth/login' and request.method=='POST':
            if origin!=self.origin or request.headers.get('x-safesite-login')!='1' or not request.headers.get('content-type','').startswith('application/json'):
                return JSONResponse({'detail':'Invalid login request.'},403)
            if not self.store.allow('login:global',30,900):return JSONResponse({'detail':'Too many attempts. Try again later.'},429,headers={'Retry-After':'900'})
            body=bytearray()
            async for chunk in request.stream():
                body.extend(chunk)
                if len(body)>4096:return JSONResponse({'detail':'Request too large.'},413)
            try:
                data=json.loads(body);username=data.get('username','');password=data.get('password','')
                if not isinstance(username,str) or not isinstance(password,str):raise ValueError()
            except (ValueError,AttributeError):return JSONResponse({'detail':'Invalid login request.'},400)
            # Unknown usernames share one bucket; attacker-controlled inputs cannot grow the table indefinitely.
            account=username if username in self.store.users else 'unknown'
            if not self.store.allow('login:'+account,5,900):return JSONResponse({'detail':'Too many attempts. Try again later.'},429,headers={'Retry-After':'900'})
            matched=await run_in_threadpool(password_matches,password,self.store.users.get(username,self.store.dummy))
            if not matched or username not in self.store.users:return JSONResponse({'detail':'Invalid username or password.'},401)
            old=request.cookies.get(COOKIE)
            if old:self.store.revoke(old)
            token,csrf=self.store.issue(username)
            response=JSONResponse({'username':username,'csrf':csrf})
            response.set_cookie(COOKIE,token,max_age=8*3600,secure=True,httponly=True,samesite='strict',path='/')
            return response
        token=request.cookies.get(COOKIE);session=self.store.lookup(token)
        if not session and self.visitors:
            session = self.visitors.identify(request)
            if session is not None and not isinstance(session,dict):
                return session
        if not session:
            if path=='/':return RedirectResponse('/invite' if self.store.invite_hash else '/login',303)
            return JSONResponse({'detail':'Authentication required.'},401)
        if not self.store.allow('requests:'+request.scope.get('visitor_id',session['username']),240,60):return JSONResponse({'detail':'Too many requests. Try again shortly.'},429,headers={'Retry-After':'60'})
        if request.method not in ('GET','HEAD','OPTIONS'):
            if origin!=self.origin or not hmac.compare_digest(request.headers.get('x-csrf-token',''),session['csrf']):return JSONResponse({'detail':'Invalid CSRF token.'},403)
        if path==RESET_PATH:
            if session['username']!='owner':
                return JSONResponse({'detail':'Owner access required.'},403)
            if self.reset_history is None:
                return JSONResponse({'detail':'Not found.'},404)
            if request.method=='GET':
                return JSONResponse({'available':True})
            if request.method=='POST':
                body=bytearray()
                async for chunk in request.stream():
                    if len(body)+len(chunk)>6:
                        return JSONResponse({'detail':'Type DELETE to confirm.'},400)
                    body.extend(chunk)
                if body!=b'DELETE':
                    return JSONResponse({'detail':'Type DELETE to confirm.'},400)
                try:
                    backup=await run_in_threadpool(self.reset_history)
                except HistoryBusy:
                    return JSONResponse({'error':'busy'},409)
                except PhotoCleanupError:
                    logger.exception('Inspection history cleared with incomplete photo cleanup')
                    return JSONResponse({'error':'photo_cleanup'},500)
                except Exception:
                    logger.exception('Inspection history reset failed before database deletion committed')
                    return JSONResponse({'error':'reset_failed'},500)
                return JSONResponse({'backup':backup})
            return JSONResponse({'detail':'Method not allowed.'},405,headers={'Allow':'GET, POST'})
        if path=='/auth/session' and request.method=='GET':return JSONResponse({'username':session['username'],'csrf':session['csrf'],'source_url':self.source_url})
        if path=='/auth/logout' and request.method=='POST':
            if 'visitor_id' in request.scope:
                from .visitors import COOKIE as guest_cookie
                response=JSONResponse({'ok':True})
                response.delete_cookie(guest_cookie,secure=True,httponly=True,path='/')
                return response
            self.store.revoke(token);response=JSONResponse({'ok':True});response.delete_cookie(COOKIE,secure=True,httponly=True,samesite='strict',path='/');return response
        if path=='/api/inspections/analyze':
            if not self.store.allow('inference:'+session['username'],10,60):return JSONResponse({'detail':'Too many analysis requests. Try again shortly.'},429,headers={'Retry-After':'60'})
        return None
