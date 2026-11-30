"""Probe-only process wrapper: safe actual dependency spans, never used for qualification."""
import contextvars,itertools,json,os,sys,time
from pathlib import Path
import httpx

label,destination,port=sys.argv[1:4]
reuse_verified_context='--reuse-verified-context' in sys.argv[4:]
verified_context=httpx.create_ssl_context(verify=True,trust_env=False) if reuse_verified_context else None
handle=Path(destination).open('a',buffering=1)
trace=contextvars.ContextVar('proof_trace',default=None)
identities=itertools.count(1)
def route(path):
    if path.endswith('/input'):return 'draft_save'
    if '/operations/' in path:return 'operation_outcome'
    if path.endswith('/draft-context'):return 'draft_context'
    if path.endswith('/draft-choices'):return 'choices'
    if path.endswith('/me/draft/start'):return 'draft_start'
    if '/drafts/' in path:return 'draft_read'
    if path.endswith('/current-session'):return 'current_session'
    if path.endswith('/organization-context'):return 'organization_context'
    if path.endswith('/people-setup-references'):return 'people_setup_references'
    if path.endswith('/check'):return 'capability_check'
    if path.endswith('/employment/me'):return 'employment_read'
    if path.endswith('/user'):return 'provider_user'
    if path.endswith('/health'):return 'health'
    return 'other'
def record(event,**fields):
    handle.write(json.dumps(dict(service=label,pid=os.getpid(),event=event,trace=trace.get(),at_ms=time.time()*1000,**fields))+'\n')
original_init=httpx.AsyncClient.__init__
def initialize(self,*args,**kwargs):
    start=time.perf_counter()
    if reuse_verified_context:kwargs.setdefault('verify',verified_context)
    try:return original_init(self,*args,**kwargs)
    finally:record('client_init',elapsed_ms=(time.perf_counter()-start)*1000)
record('diagnostic_configuration',reuse_verified_context=reuse_verified_context,httpx_version=httpx.__version__,verification='httpx.create_ssl_context(verify=True,trust_env=False)' if reuse_verified_context else 'unmodified-per-call-default')
httpx.AsyncClient.__init__=initialize
original_send=httpx.AsyncClient.send
async def send(self,request,*args,**kwargs):
    start=time.perf_counter();status=None;failure_type=None
    try:
        response=await original_send(self,request,*args,**kwargs);status=response.status_code;return response
    except BaseException as error:failure_type=type(error).__name__;raise
    finally:record('outgoing',route=route(request.url.path),method=request.method,status=status,failure_type=failure_type,elapsed_ms=(time.perf_counter()-start)*1000)
httpx.AsyncClient.send=send
sys.path.insert(0,os.getcwd())
import main,uvicorn
class Observe:
    def __init__(self,app):self.app=app
    async def __call__(self,scope,receive,send):
        if scope['type']!='http':return await self.app(scope,receive,send)
        token=trace.set(next(identities));start=time.perf_counter();status=None;failure_type=None
        async def observed_send(message):
            nonlocal status
            if message['type']=='http.response.start':status=message['status']
            await send(message)
        try:await self.app(scope,receive,observed_send)
        except BaseException as error:failure_type=type(error).__name__;raise
        finally:
            record('incoming',route=route(scope['path']),method=scope['method'],status=status,failure_type=failure_type,elapsed_ms=(time.perf_counter()-start)*1000);trace.reset(token)
uvicorn.run(Observe(main.app),host='127.0.0.1',port=int(port),access_log=False,log_level='warning')
