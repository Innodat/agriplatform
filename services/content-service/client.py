"""Server-side streaming client for the Content HTTP contract.

Applications retain current user authorization and expose their own authenticated route.
This module accepts no provider URL and never retries a partially consumed response.
"""
from contextlib import asynccontextmanager
from dataclasses import dataclass
from urllib.parse import urlsplit
from uuid import UUID
import re
from contracts import ERROR_ID_HEADER
import httpx


@dataclass
class ContentError(Exception):
    status: int
    error_id: str


class ContentClient:
    def __init__(self,base_url,service_key,application_id,transport=None):
        parsed=urlsplit(base_url)
        if parsed.scheme not in ('http','https') or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError('content_service_address_invalid')
        self.base_url=base_url.rstrip('/');self.key=service_key;self.application_id=application_id;self.transport=transport

    @asynccontextmanager
    async def read(self,identity,owner,*,account_id,actor_id,operation_id,method='GET',range_header=None,if_range=None):
        identity=str(UUID(str(identity)))
        if method not in ('GET','HEAD') or owner.get('application_id')!=self.application_id:raise ValueError('content_request_invalid')
        headers={'X-Service-Key':self.key,'X-Initiator-Account-Id':str(UUID(str(account_id))),
                 'X-Initiator-Actor-Id':str(UUID(str(actor_id))),'X-Operation-Id':str(UUID(str(operation_id)))}
        if range_header is not None:headers['Range']=range_header
        if if_range is not None:headers['If-Range']=if_range
        async with httpx.AsyncClient(transport=self.transport,timeout=httpx.Timeout(connect=5,read=30,write=30,pool=5),follow_redirects=False,trust_env=False) as client:
            try:
                async with client.stream(method,self.base_url+'/v2/objects/'+identity+'/bytes',params=owner,headers=headers) as response:
                    if response.status_code not in (200,206):
                        if method=='HEAD':
                            code=response.headers.get(ERROR_ID_HEADER,'')
                            if re.fullmatch(r'content\.[a-z][a-z0-9_]{0,95}',code) is None:code='content.invalid_response'
                        else:
                            data=b''
                            async for part in response.aiter_bytes(4096):
                                data+=part
                                if len(data)>65536:raise ContentError(503,'content.invalid_response')
                            try:
                                import json
                                code=json.loads(data)['error_id']
                                if not isinstance(code,str) or not code.startswith('content.') or len(code)>128:raise ValueError()
                            except (ValueError,KeyError,TypeError):code='content.invalid_response'
                        raise ContentError(response.status_code,code)
                    if (response.headers.get('x-content-id')!=identity
                        or response.headers.get('cache-control')!='private, no-store'
                        or response.headers.get('x-content-type-options')!='nosniff'
                        or not response.headers.get('etag','').startswith('"')
                        or not response.headers.get('content-length','').isdigit()
                        or response.status_code==206 and 'content-range' not in response.headers):
                        raise ContentError(503,'content.invalid_response')
                    yield response
            except httpx.HTTPError:raise ContentError(503,'content.unavailable') from None
