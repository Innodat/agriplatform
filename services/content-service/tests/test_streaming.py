"""Transport contracts; actual S3/SQL/large transfer proof is a separate root qualifier."""
import importlib.util
from pathlib import Path
import sys
import pytest
OWNER=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(OWNER))

def test_authorized_single_ranges_are_exact():
    from streaming import byte_range
    assert byte_range('bytes=2-4',10)==(2,4)
    assert byte_range('bytes=2-',10)==(2,9)
    assert byte_range('bytes=-3',10)==(7,9)
    assert byte_range('bytes=0-99',10)==(0,9)

@pytest.mark.parametrize('value',['bytes=0-1,3-4','bytes=x-2','bytes=-0','items=0-2','bytes=5-2'])
def test_unsupported_ranges_release_no_bytes(value):
    from streaming import byte_range,RangeFailure
    with pytest.raises(RangeFailure):byte_range(value,10)

def test_unsatisfiable_range_is_distinct():
    from streaming import byte_range,RangeFailure
    with pytest.raises(RangeFailure) as error:byte_range('bytes=10-',10)
    assert error.value.status==416

def test_limiter_has_separate_global_and_account_bounds():
    from streaming import Capacity
    capacity=Capacity(total=3,per_account=2)
    a=capacity.acquire('account-a');b=capacity.acquire('account-a')
    assert capacity.acquire('account-a') is None
    c=capacity.acquire('account-b');assert c is not None
    assert capacity.acquire('account-c') is None
    a();a();assert capacity.acquire('account-a') is not None
    b();c()


def run_transfer(data, digest=None, close_error=False, advertised=None, fail_after=None, send_failure=False):
    import asyncio, hashlib
    from contextlib import asynccontextmanager
    from starlette.requests import Request
    import streaming
    events=[];sent=[];size=advertised if advertised is not None else len(data)
    class Upstream:
        status_code=200
        headers={'content-length':str(size),'etag':'"fixed"'}
        async def aiter_raw(self,chunk_size):
            for offset in range(0,len(data),2):
                if fail_after is not None and offset>=fail_after:raise RuntimeError('secret provider URL')
                yield data[offset:offset+2]
    class Storage:
        @asynccontextmanager
        async def open_fixed_async(self,*args):
            try:yield Upstream()
            finally:
                events.append('closed')
                if close_error:raise RuntimeError('secret provider URL')
    async def audit(event):events.append(event)
    async def execute():
        row=dict(id='object',sha256=digest or hashlib.sha256(data).hexdigest(),size=size,media_type='text/plain',provider_bucket='bucket',provider_key='key',provider_version=None,provider_etag='"fixed"')
        response=await streaming.prepare(Request({'type':'http','method':'GET','headers':[]}),row,Storage(),audit=audit)
        async def receive():await asyncio.Future()
        async def send(message):
            if message['type']=='http.response.body':
                sent.append(message.get('body',b''))
                if send_failure:raise asyncio.CancelledError()
        try:await response({'type':'http','method':'GET','asgi':{'spec_version':'2.4'}},receive,send)
        except (streaming.TransferFailure,asyncio.CancelledError):events.append('incomplete')
    asyncio.run(execute())
    return b''.join(sent),events


def test_digest_failure_withholds_final_bytes_and_releases_capacity():
    import streaming
    body,events=run_transfer(b'abcdef',digest='0'*64)
    assert body==b'abcd'
    assert 'read_failed' in events and 'read_completed' not in events
    assert streaming.CAPACITY.active==0


def test_complete_body_and_safe_cleanup():
    import streaming
    body,events=run_transfer(b'abcdef',close_error=True)
    assert body==b'abcdef'
    assert events.count('closed')==1
    assert events.count('read_completed')==1
    assert streaming.CAPACITY.active==0


def test_truncated_provider_aborts_before_declared_length():
    body,events=run_transfer(b'abcdef',advertised=8)
    assert body==b'abcd' and 'read_failed' in events and 'read_completed' not in events


def test_post_header_provider_error_never_appends_json_or_provider_details():
    body,events=run_transfer(b'abcdef',fail_after=4)
    assert body==b'ab' and 'read_failed' in events


def test_cancelled_downstream_closes_provider_and_recovers_permit():
    import streaming
    body,events=run_transfer(b'abcdef',send_failure=True)
    assert body==b'ab' and events.count('closed')==1
    assert 'read_failed' in events and streaming.CAPACITY.active==0


def test_total_deadline_aborts_and_releases_permit(monkeypatch):
    import streaming
    monkeypatch.setattr(streaming,'TOTAL_SECONDS',.00000001)
    body,events=run_transfer(b'abcdef')
    assert len(body)<6 and 'read_failed' in events and streaming.CAPACITY.active==0


def test_active_types_and_untrusted_names_are_download_only():
    from streaming import safe_headers
    headers=safe_headers({'media_type':'text/html','id':'object','sha256':'0'*64},'inline','../evil\r\nInjected:yes.html')
    assert headers['Content-Disposition'].startswith('attachment;')
    assert '\r' not in headers['Content-Disposition'] and '\n' not in headers['Content-Disposition']
    assert headers['X-Content-Type-Options']=='nosniff'
