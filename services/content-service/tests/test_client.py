import asyncio
from pathlib import Path
import sys
from uuid import uuid4
import httpx
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from client import ContentClient,ContentError


def invoke(handler):
    async def run():
        client=ContentClient('http://content','secret','pts',transport=httpx.MockTransport(handler))
        async with client.read(uuid4(),{'application_id':'pts','kind':'application'},account_id=uuid4(),actor_id=uuid4(),operation_id=uuid4()) as response:
            return await response.aread()
    return asyncio.run(run())


def test_client_preserves_typed_conflicts():
    with pytest.raises(ContentError) as error:invoke(lambda request:httpx.Response(409,json={'error_id':'content.not_ready'}))
    assert error.value.error_id=='content.not_ready'


def test_client_rejects_provider_redirect_without_following():
    calls=[]
    def handler(request):calls.append(request.url);return httpx.Response(307,headers={'location':'https://provider/secret'})
    with pytest.raises(ContentError):invoke(handler)
    assert len(calls)==1


def test_client_requires_private_bound_representation():
    with pytest.raises(ContentError):invoke(lambda request:httpx.Response(200,content=b'bytes'))
