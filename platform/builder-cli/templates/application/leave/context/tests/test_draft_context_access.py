

@pytest.mark.parametrize('mismatch',['account_id','actor_id','person_id','membership_id','authorization_scope','resource_scope','permission'])
def test_current_access_checks_bind_account_person_resource_scope_and_permission(mismatch):
    from access_client import AccessClient
    from transaction_context import Budget
    from datetime import timedelta
    async def handler(req):
        if req.url.path.endswith('current-session'):return httpx.Response(200,json=dict(account_id=ACCOUNT,session_id=str(uuid4()),credential_expires_at=(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat(),observed_at=NOW.isoformat()))
        import json
        permission=json.loads(req.content)['permission'];d=(await Access().own('x',ORG,None)).decision.model_dump();d['permission']=permission
        if permission.endswith('manage'):
            if mismatch in ('account_id','actor_id','person_id'):d[mismatch]=str(uuid4())
            elif mismatch=='membership_id':d[mismatch]='20'
            elif mismatch=='authorization_scope':d[mismatch]['org_id']=str(uuid4())
            elif mismatch=='resource_scope':d[mismatch]['person_id']=str(uuid4())
            else:d[mismatch]='leave.request.own.read'
        return httpx.Response(200,json=d)
    async def execute():
        client=AccessClient('http://localhost:8191','s'*40,'c'*40,'p'*40,transport=httpx.MockTransport(handler))
        with pytest.raises(Failure) as e:await client.own('Bearer x',ORG,Budget())
        assert e.value.error_id=='authorization_unavailable'
    asyncio.run(execute())

@pytest.mark.parametrize('recheck', ['allowed','denied','unavailable','changed_identity'])
def test_manage_denial_rechecks_own_read_before_people_or_configuration(recheck):
    from access_client import AccessClient
    from datetime import timedelta
    import json
    reads=[]
    async def handler(req):
        if req.url.path.endswith('current-session'):
            return httpx.Response(200,json=dict(account_id=ACCOUNT,session_id=str(uuid4()),credential_expires_at=(datetime.now(timezone.utc)+timedelta(hours=1)).isoformat(),observed_at=NOW.isoformat()))
        permission=json.loads(req.content)['permission']
        if permission.endswith('manage'):return httpx.Response(403,json=dict(error_id='access_denied',error='safe',details={}))
        reads.append(permission)
        if len(reads)>1 and recheck in ('denied','unavailable'):
            return httpx.Response(403 if recheck=='denied' else 503,json=dict(error_id='access_denied' if recheck=='denied' else 'authorization_unavailable',error='safe',details={}))
        value=(await Access().own('x',ORG,None)).decision.model_dump()
        if len(reads)>1 and recheck=='changed_identity':value['actor_id']=str(uuid4())
        return httpx.Response(200,json=value)
    access=AccessClient('http://localhost:8191','s'*40,'c'*40,'p'*40,transport=httpx.MockTransport(handler));people=People();config=Config()
    r=request(access,people,config)
    assert len(reads)==2
    if recheck=='allowed':
        assert r.status_code==200 and r.json()['editability']==dict(status='read_only',reason='permission_missing')
        assert people.calls==[None] and not config.calls
    else:
        assert r.status_code==(403 if recheck=='denied' else 503)
        assert not people.calls and not config.calls and 'employment_id' not in r.text
