"""Live-provider semantics and cancellation of the actual async owner work."""
import asyncio
import sys
import time
from pathlib import Path
from uuid import UUID
import httpx
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from access_errors import AccessFailure as StudiesFailure
from account_identity import live_account
from database import transaction
from studies_identity import bound_actor
from studies_contract import Operation,AccountCheck,decode
ACCOUNT=UUID('11111111-1111-4111-8111-111111111111')
ENV={'SUPABASE_URL':'https://synthetic.invalid','SUPABASE_ANON_KEY':'synthetic'}
GOOD={'id':str(ACCOUNT),'email':'reader@example.invalid','email_confirmed_at':'2026-01-01T00:00:00Z','is_anonymous':False}

def provider(monkeypatch,value,status=200,delay=False):
    original=httpx.AsyncClient
    async def respond(request):
        if delay:await asyncio.sleep(30)
        return httpx.Response(status,json=value)
    monkeypatch.setattr(httpx,'AsyncClient',lambda **options:original(transport=httpx.MockTransport(respond),**options))

def test_live_verified_primary_account_and_pending_change(monkeypatch):
    provider(monkeypatch,{**GOOD,'new_email':'pending@example.invalid'})
    assert asyncio.run(live_account('Bearer synthetic',time.monotonic()+3,ENV))==ACCOUNT

@pytest.mark.parametrize('patch,status,error',[
    ({'email_confirmed_at':None},403,'identity.verification_required'),
    ({'email':''},403,'identity.verification_required'),
    ({'is_anonymous':True},403,'access_denied'),
    ({'deleted_at':'2026-01-01T00:00:00Z'},403,'access_denied'),
    ({'banned_until':'9999-01-01T00:00:00Z'},403,'access_denied'),
    ({'email_confirmed_at':'not-a-date'},503,'authorization_unavailable'),
    ({'id':'00000000-0000-0000-0000-000000000000'},503,'authorization_unavailable'),
    ({'id':True},503,'authorization_unavailable'),
])
def test_safe_live_current_eligibility(monkeypatch,patch,status,error):
    provider(monkeypatch,{**GOOD,**patch})
    with pytest.raises(StudiesFailure) as failed:asyncio.run(live_account('Bearer synthetic',time.monotonic()+3,ENV))
    assert (failed.value.status,failed.value.error_id)==(status,error)

@pytest.mark.parametrize('status,error',[(401,'authentication_required'),(403,'authentication_required'),(500,'authorization_unavailable')])
def test_safe_provider_errors(monkeypatch,status,error):
    provider(monkeypatch,{'sensitive':'never surfaced'},status)
    with pytest.raises(StudiesFailure) as failed:asyncio.run(live_account('Bearer synthetic',time.monotonic()+3,ENV))
    assert failed.value.error_id==error

def test_provider_deadline_cancels_real_async_work(monkeypatch):
    provider(monkeypatch,GOOD,delay=True)
    started=time.monotonic()
    with pytest.raises(StudiesFailure):asyncio.run(live_account('Bearer synthetic',started+.02,ENV))
    assert time.monotonic()-started<1

@pytest.mark.parametrize('row',[None,{'account_id':str(ACCOUNT),'actor_id':False},{'account_id':str(ACCOUNT),'actor_id':'00000000-0000-0000-0000-000000000000'}])
def test_invalid_owner_evidence_fails_closed(row):
    with pytest.raises(StudiesFailure):bound_actor(row,ACCOUNT)

def test_absent_mapping_distinct_from_invalid_profile():
    assert bound_actor({'account_id':ACCOUNT,'actor_id':None},ACCOUNT,True) is None
    with pytest.raises(StudiesFailure):bound_actor(None,ACCOUNT,True)

def test_async_db_execution_cancellation_rolls_back_without_continuing():
    from contextlib import asynccontextmanager
    events=[]
    class DB:
        @asynccontextmanager
        async def begin(self):
            try:yield self
            finally:events.append('closed')
        async def execute(self,*args):
            try:await asyncio.sleep(30)
            finally:events.append('cancelled')
            events.append('unsafe_continuation')
    with pytest.raises(StudiesFailure):asyncio.run(transaction(DB(),ACCOUNT,time.monotonic()+.02,'SELECT 1'))
    assert events==['cancelled','closed']

@pytest.mark.parametrize('raw',[b'{}',b'{"operation_id":true}',b'{"operation_id":"00000000-0000-0000-0000-000000000000"}',b'{"operation_id":"a","operation_id":"b"}',b'\xef\xbb\xbf{}',b' '*4097,b'[]',b'NaN'])
def test_closed_enrollment_decoder(raw):
    with pytest.raises((ValueError,TypeError)):decode(raw,Operation)

@pytest.mark.parametrize('state,code',[('IS003','access_denied'),('IS006','identity.verification_required')])
def test_confirmed_identity_sql_outcomes_have_closed_denial_mapping(state,code):
    import psycopg
    from contextlib import asynccontextmanager
    class Refusal(psycopg.DatabaseError):sqlstate=state
    class DB:
        @asynccontextmanager
        async def begin(self):yield self
        async def execute(self,*args):raise Refusal('sensitive provider/profile message')
    with pytest.raises(StudiesFailure) as failed:asyncio.run(transaction(DB(),ACCOUNT,time.monotonic()+3,'SELECT 1'))
    assert (failed.value.status,failed.value.error_id)==(403,code)


class DedicatedDriver:
    """Injected Psycopg plumbing; establishes adapter ordering, not server rollback."""
    def __init__(self, phase=None, failure=None, rows=None):
        from types import SimpleNamespace
        self.events=[];self.phase=phase;self.failure=failure;self.rows=rows or []
        self.pgconn=SimpleNamespace(finish=lambda:self.events.append('finish'))
        self.description=True
    async def step(self,phase):
        self.events.append(phase)
        if self.phase==phase:
            if self.failure is not None:raise self.failure
            try:await asyncio.sleep(30)
            finally:self.events.append(phase+'-cancelled')
    async def connect(self,url,**options):
        self.url=url;self.options=options
        await self.step('connect');return self
    def transaction(self):
        from contextlib import asynccontextmanager
        @asynccontextmanager
        async def context():
            await self.step('enter')
            try:yield self
            finally:await self.step('exit')
        return context()
    async def execute(self,sql,parameters):
        self.events.append((sql,parameters))
        if sql.startswith('SELECT owner_call'):
            await self.step('query')
        return self
    async def fetchall(self):return self.rows
    async def close(self):self.events.append('close')


def dedicated(monkeypatch,driver):
    import psycopg
    from database import AsyncDatabase
    monkeypatch.setattr(psycopg.AsyncConnection,'connect',driver.connect)
    return AsyncDatabase('postgresql+psycopg://restricted@synthetic.invalid/database')


async def observe_timer_disposal(monkeypatch,driver,operation):
    loop=asyncio.get_running_loop();original=loop.call_at;timers=[]
    def call_at(when,callback,*args,**kwargs):
        handle=original(when,callback,*args,**kwargs)
        if callback==driver.pgconn.finish:timers.append(handle)
        return handle
    monkeypatch.setattr(loop,'call_at',call_at)
    try:return await operation
    finally:
        assert all(timer.cancelled() for timer in timers)
        assert len(timers)==(0 if driver.phase=='connect' else 1)


def test_dedicated_adapter_exact_sql_context_binding_and_timer_disposal(monkeypatch):
    driver=DedicatedDriver(rows=[{'answer':42}]);db=dedicated(monkeypatch,driver)
    async def run():
        loop=asyncio.get_running_loop();original=loop.call_at;timers=[]
        def call_at(when,callback,*args,**kwargs):
            handle=original(when,callback,*args,**kwargs)
            if callback==driver.pgconn.finish:timers.append(handle)
            return handle
        monkeypatch.setattr(loop,'call_at',call_at)
        deadline=time.monotonic()+.04
        assert await transaction(db,ACCOUNT,deadline,'SELECT owner_call(:value), 1::int',{'value':'bound'},readonly=True)=={'answer':42}
        assert len(timers)==1 and timers[0].cancelled()
        await asyncio.sleep(.06)
        assert 'finish' not in driver.events
    asyncio.run(run())
    from psycopg.rows import dict_row
    assert driver.url=='postgresql://restricted@synthetic.invalid/database'
    assert driver.options=={'connect_timeout':1,'row_factory':dict_row}
    statements=[event for event in driver.events if isinstance(event,tuple)]
    assert statements[0]==('SET TRANSACTION READ ONLY',None)
    assert statements[1][0]=="SELECT set_config('app.context_kind','user',true),set_config('app.account_id',%(account)s,true),set_config('app.actor_id','',true),set_config('app.org_id','',true),set_config('statement_timeout',%(statement)s,true),set_config('lock_timeout',%(lock)s,true),set_config('idle_in_transaction_session_timeout',%(idle)s,true)"
    parameters=statements[1][1]
    assert parameters['account']==str(ACCOUNT)
    assert 0<int(parameters['lock'])<=int(parameters['statement'])<=int(parameters['idle'])<=40
    assert statements[2]==('SELECT owner_call(%(value)s), 1::int',{'value':'bound'})
    assert driver.events[-3:]==['query','exit','close']


@pytest.mark.parametrize('phase',['connect','query','exit'])
def test_dedicated_adapter_deadline_cancels_each_phase(monkeypatch,phase):
    driver=DedicatedDriver(phase);db=dedicated(monkeypatch,driver)
    started=time.monotonic()
    with pytest.raises(StudiesFailure) as failed:
        asyncio.run(observe_timer_disposal(monkeypatch,driver,transaction(db,ACCOUNT,started+.02,'SELECT owner_call()')))
    assert (failed.value.status,failed.value.error_id)==(503,'authorization_unavailable')
    assert time.monotonic()-started<1
    assert phase+'-cancelled' in driver.events
    assert ('close' in driver.events)==(phase!='connect')


@pytest.mark.parametrize('phase',['connect','query','exit'])
def test_dedicated_adapter_caller_cancellation_propagates_and_disposes_timer(monkeypatch,phase):
    driver=DedicatedDriver(phase);db=dedicated(monkeypatch,driver)
    async def run():
        loop=asyncio.get_running_loop();original=loop.call_at;timers=[]
        def call_at(when,callback,*args,**kwargs):
            handle=original(when,callback,*args,**kwargs)
            if callback==driver.pgconn.finish:timers.append(handle)
            return handle
        monkeypatch.setattr(loop,'call_at',call_at)
        task=asyncio.create_task(transaction(db,ACCOUNT,time.monotonic()+3,'SELECT owner_call()'))
        for _ in range(100):
            if phase in driver.events:break
            await asyncio.sleep(.001)
        assert phase in driver.events
        task.cancel()
        with pytest.raises(asyncio.CancelledError):await task
        assert all(timer.cancelled() for timer in timers)
        assert len(timers)==(0 if phase=='connect' else 1)
    asyncio.run(run())
    assert driver.events[-1]==('connect-cancelled' if phase=='connect' else 'close')


@pytest.mark.parametrize('phase',['connect','query','exit'])
def test_dedicated_adapter_driver_failure_preserves_safe_error(monkeypatch,phase):
    import psycopg
    driver=DedicatedDriver(phase,psycopg.OperationalError('sensitive driver detail'));db=dedicated(monkeypatch,driver)
    with pytest.raises(StudiesFailure) as failed:
        asyncio.run(observe_timer_disposal(monkeypatch,driver,transaction(db,ACCOUNT,time.monotonic()+3,'SELECT owner_call()',error_id='identity.setup_unavailable')))
    assert (failed.value.status,failed.value.error_id)==(503,'identity.setup_unavailable')
    assert ('close' in driver.events)==(phase!='connect')


def test_expired_deadline_never_opens_dedicated_connection(monkeypatch):
    driver=DedicatedDriver();db=dedicated(monkeypatch,driver)
    with pytest.raises(StudiesFailure):asyncio.run(transaction(db,ACCOUNT,time.monotonic()-1,'SELECT owner_call()'))
    assert driver.events==[]


@pytest.mark.parametrize('rows,expected',[([],None),([{'value':1}],{'value':1})])
def test_dedicated_adapter_row_cardinality(monkeypatch,rows,expected):
    driver=DedicatedDriver(rows=rows);db=dedicated(monkeypatch,driver)
    assert asyncio.run(transaction(db,ACCOUNT,time.monotonic()+3,'SELECT owner_call()'))==expected
    assert driver.events[-2:]==['exit','close']


def test_dedicated_adapter_multiple_rows_preserves_existing_value_error(monkeypatch):
    driver=DedicatedDriver(rows=[{'value':1},{'value':2}]);db=dedicated(monkeypatch,driver)
    with pytest.raises(ValueError,match='owner_row_count'):
        asyncio.run(transaction(db,ACCOUNT,time.monotonic()+3,'SELECT owner_call()'))
    assert driver.events[-2:]==['exit','close']


def test_generic_helpers_have_neutral_owner_modules():
    import access_errors,account_identity,database,studies_identity
    assert access_errors.AccessFailure.__module__=='access_errors'
    assert account_identity.live_account.__module__=='account_identity'
    assert account_identity.account_uuid.__module__=='account_identity'
    assert database.transaction.__module__=='database'
    assert database.AsyncDatabase.__module__=='database'
    assert studies_identity.StudiesFailure is access_errors.AccessFailure
    for name in ('main','capability_check','identity_context','discovery','discovery_query','organization_entry','people_setup','identity_preferences'):
        import ast
        imports=[node for node in ast.walk(ast.parse((Path(__file__).resolve().parents[1]/(name+'.py')).read_text())) if isinstance(node,ast.ImportFrom)]
        assert not any(node.module=='studies_identity' for node in imports),name


def test_provider_keeps_fresh_clients_and_captured_verified_tls(monkeypatch):
    original=httpx.AsyncClient;clients=[];options=[]
    async def respond(request):return httpx.Response(200,json=GOOD)
    def client(**kwargs):
        options.append(kwargs)
        value=original(transport=httpx.MockTransport(respond),**kwargs);clients.append(value);return value
    monkeypatch.setattr(httpx,'AsyncClient',client)
    async def run():
        for _ in range(2):assert await live_account('Bearer synthetic',time.monotonic()+3,ENV)==ACCOUNT
    asyncio.run(run())
    assert clients[0] is not clients[1] and all(client.is_closed for client in clients)
    assert options[0]['verify'] is options[1]['verify']
    assert options[0]['verify'].check_hostname
    assert all(option['follow_redirects'] is False and option['timeout']<=2 for option in options)
