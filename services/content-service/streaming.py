"""Authorized fixed-byte transport. No database transaction is held by this module."""
import asyncio
import anyio
from datetime import datetime,timezone
import hashlib
import inspect
import re
from threading import Lock
import time
from urllib.parse import quote
from uuid import uuid4
from fastapi.responses import JSONResponse,Response,StreamingResponse
from contracts import error_headers
from diagnostics import emit

BUFFER=1024*1024
TOTAL_SECONDS=900
AUDIT_SECONDS=2

class RangeFailure(ValueError):
    def __init__(self,status,code):self.status=status;self.code=code

class TransferFailure(RuntimeError):pass

def byte_range(value,size):
    if not isinstance(value,str) or len(value)>200:raise RangeFailure(400,'invalid_range')
    if ',' in value:raise RangeFailure(400,'unsupported_range')
    match=re.fullmatch(r'bytes=([0-9]{0,19})-([0-9]{0,19})',value)
    if not match or not any(match.groups()):raise RangeFailure(400,'invalid_range')
    left,right=match.groups()
    if not left:
        length=int(right)
        if length<=0:raise RangeFailure(400,'invalid_range')
        return max(0,size-length),size-1
    start=int(left);end=int(right) if right else size-1
    if right and end<start:raise RangeFailure(400,'invalid_range')
    if start>=size:raise RangeFailure(416,'range_not_satisfiable')
    return start,min(end,size-1)

class Capacity:
    def __init__(self,total=16,per_account=2):
        self.total=total;self.per_account=per_account;self.active=0;self.accounts={};self.lock=Lock()
    def acquire(self,account):
        account=str(account) if account is not None else None
        with self.lock:
            if self.active>=self.total or (account is not None and self.accounts.get(account,0)>=self.per_account):return None
            self.active+=1
            if account is not None:self.accounts[account]=self.accounts.get(account,0)+1
        released=False
        def release():
            nonlocal released
            with self.lock:
                if released:return
                released=True;self.active-=1
                if account is not None:
                    self.accounts[account]-=1
                    if not self.accounts[account]:del self.accounts[account]
        return release

CAPACITY=Capacity()

def error(status,code,headers=None):
    return JSONResponse({'error_id':'content.'+code,'error':'Request could not be completed','details':{}},status_code=status,headers={**(headers or {}),**error_headers('content.'+code)})

def representation(row):return '"'+hashlib.sha256((str(row['id'])+':'+row['sha256']).encode()).hexdigest()+'"'

def safe_headers(row,presentation,filename):
    mime=row['media_type'];allowed={'application/pdf','image/jpeg','image/png','text/plain','application/xml','text/html','application/json','application/octet-stream'}
    if mime not in allowed:mime='application/octet-stream'
    disposition='inline' if presentation=='inline' and mime=='application/pdf' else 'attachment'
    name=filename if isinstance(filename,str) and filename else str(row['id'])+('.pdf' if mime=='application/pdf' else '.bin')
    name=''.join(c for c in name if c not in '\r\n\x00' and ord(c)>=32).replace('/','_').replace('\\','_')[:180] or 'download'
    ascii_name=re.sub(r'[^a-zA-Z0-9._ -]','_',name).strip(' .') or 'download'
    return {'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff','Accept-Ranges':'bytes',
            'Content-Type':mime,'Content-Disposition':disposition+'; filename="'+ascii_name+'"; filename*=UTF-8\'\''+quote(name,safe=''),
            'ETag':representation(row),'X-Content-ID':str(row['id'])}

async def observe(audit,name):
    if audit is None:return
    result=audit(name)
    if inspect.isawaitable(result):await asyncio.wait_for(result,AUDIT_SECONDS)

class ManagedStream(StreamingResponse):
    def __init__(self,iterator,cleanup,deadline,**kwargs):super().__init__(iterator,**kwargs);self.cleanup=cleanup;self.deadline=deadline
    async def __call__(self,scope,receive,send):
        completed=False;cancelled=False
        async def observed_send(message):
            nonlocal completed,cancelled
            try:await send(message)
            except (asyncio.CancelledError,OSError):
                cancelled=True
                raise
            if message['type']=='http.response.body' and not message.get('more_body',False):completed=True
        try:
            async with asyncio.timeout_at(self.deadline):
                await super().__call__(scope,receive,observed_send)
        finally:
            try:await self.body_iterator.aclose()
            finally:await self.cleanup(completed,cancelled)

class ManagedHead(Response):
    def __init__(self,cleanup,deadline,**kwargs):super().__init__(**kwargs);self.cleanup=cleanup;self.deadline=deadline
    async def __call__(self,scope,receive,send):
        completed=False;cancelled=False
        async def observed_send(message):
            nonlocal completed,cancelled
            try:await send(message)
            except (asyncio.CancelledError,OSError):
                cancelled=True
                raise
            if message['type']=='http.response.body' and not message.get('more_body',False):completed=True
        try:
            async with asyncio.timeout_at(self.deadline):
                await super().__call__(scope,receive,observed_send)
        finally:await self.cleanup(completed,cancelled)


async def prepare(request,row,storage,caller_account=None,presentation='attachment',filename=None,audit=None,operation_id=None):
    """Called only after exact service/owner/readiness authorization has finished."""
    operation_id=operation_id or uuid4();started=time.monotonic()
    def diagnostic(action,category,outcome):
        emit(action,category,outcome,operation_id,content_id=row['id'],duration_ms=(time.monotonic()-started)*1000)
    async def record(name):
        try:await observe(audit,name)
        except Exception:
            diagnostic('audit','audit_unavailable','failed')
            raise
    headers=safe_headers(row,presentation,filename);size=int(row['size']);status=200;interval=None
    if any(name in request.headers for name in ('if-match','if-none-match','if-modified-since','if-unmodified-since')):
        return error(400,'unsupported_condition')
    if request.method=='GET' and request.headers.get('range'):
        # Without a strong matching If-Range, a complete fixed representation is safe.
        condition=request.headers.get('if-range')
        if condition is None or condition==headers['ETag']:
            try:interval=byte_range(request.headers['range'],size)
            except RangeFailure as failure:
                return error(failure.status,failure.code,{'Content-Range':'bytes */'+str(size)} if failure.status==416 else None)
            status=206
    start,end=interval if interval else (0,size-1);length=end-start+1
    headers['Content-Length']=str(length)
    if interval:headers['Content-Range']=f'bytes {start}-{end}/{size}'
    release=CAPACITY.acquire(caller_account)
    if release is None:return error(429,'capacity_exceeded',{'Retry-After':'1'})
    upstream=None;context=None;entered=False;closed=False;verified=False;deadline=time.monotonic()+TOTAL_SECONDS
    async def cleanup(completed=False,cancelled=False):
        nonlocal closed
        if closed:return
        closed=True
        # BaseHTTPMiddleware cancels its child after an outer send failure. Finish
        # the existing bounded teardown/audit even while that parent scope is cancelled.
        with anyio.CancelScope(shield=True):
            try:
                if entered:
                    try:
                        async with asyncio.timeout(5):await context.__aexit__(None,None,None)
                    except Exception:diagnostic('teardown','provider_unavailable','failed')
            finally:
                release()
            diagnostic('transfer','cancelled' if cancelled else 'none' if completed and verified else 'incomplete',
                       'cancelled' if cancelled else 'completed' if completed and verified else 'failed')
            try:await record('read_completed' if completed and verified else 'read_failed')
            except Exception:pass # diagnostic failure must not append JSON to binary output
    try:
        await record('read_requested')
        if request.method=='HEAD':
            # Authorized persisted fixed identity is sufficient; no provider body needed.
            verified=True;await record('read_started')
            return ManagedHead(cleanup,deadline,status_code=200,headers={**headers,'Content-Length':str(size)})
        locator={'bucket':row['provider_bucket'],'key':row['provider_key'],'version_id':row['provider_version'],'etag':row['provider_etag']}
        diagnostic('provider_preflight','none','started')
        context=storage.open_fixed_async(locator,start if interval else None,end if interval else None)
        async with asyncio.timeout(min(30,max(.001,deadline-time.monotonic()))):
            upstream=await context.__aenter__()
            entered=True
            wanted=206 if interval else 200
            if upstream.status_code!=wanted:raise TransferFailure('content_provider_status')
            if upstream.headers.get('content-length')!=str(length):raise TransferFailure('content_provider_length')
            if upstream.headers.get('etag')!=row['provider_etag']:raise TransferFailure('content_provider_identity')
            if row['provider_version'] and upstream.headers.get('x-amz-version-id')!=row['provider_version']:raise TransferFailure('content_provider_identity')
            if interval and upstream.headers.get('content-range')!=headers['Content-Range']:raise TransferFailure('content_provider_range')
            iterator=upstream.aiter_raw(chunk_size=BUFFER)
            first=await anext(iterator,b'')
            if not first or len(first)>length:raise TransferFailure('content_provider_truncated')
        diagnostic('provider_preflight','none','completed')
    except (Exception,asyncio.CancelledError) as failure:
        diagnostic('provider_preflight','cancelled' if isinstance(failure,asyncio.CancelledError) else 'provider_unavailable','cancelled' if isinstance(failure,asyncio.CancelledError) else 'failed')
        await cleanup(False)
        if isinstance(failure,asyncio.CancelledError):raise
        return error(503,'provider_unavailable')
    async def chunks():
        nonlocal verified
        read=0;digest=hashlib.sha256()
        try:
            async with asyncio.timeout(max(.001,deadline-time.monotonic())):
                await record('read_started')
                diagnostic('transfer','none','started')
                chunk=first
                while chunk:
                    if time.monotonic()>=deadline:raise TransferFailure('content_transfer_deadline')
                    read+=len(chunk)
                    if read>length:raise TransferFailure('content_provider_overlong')
                    if not interval:digest.update(chunk)
                    following=await anext(iterator,b'')
                    if not following:
                        if read!=length or (not interval and digest.hexdigest()!=row['sha256']):
                            raise TransferFailure('content_provider_identity')
                        verified=True
                    yield chunk
                    chunk=following
        except asyncio.CancelledError:
            diagnostic('transfer','cancelled','cancelled')
            raise
        except Exception:
            diagnostic('transfer','incomplete','failed')
            raise TransferFailure('content_transfer_incomplete') from None
    return ManagedStream(chunks(),cleanup,deadline,status_code=status,headers=headers)
