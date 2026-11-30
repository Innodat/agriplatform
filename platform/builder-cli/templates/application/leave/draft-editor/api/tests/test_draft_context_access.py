

SESSION = '/v2/identity/current-session'
COMBINED = '/v2/organizations/leave-own-context'
SINGLE = '/v2/check'


class AccessWire:
    def __init__(self, manage=True, status=200, error_id=None, alter=None):
        self.manage = manage
        self.status = status
        self.error_id = error_id
        self.alter = alter
        self.calls = []
        self.client = AccessClient('http://localhost:8191', 's'*40, 'c'*40, 'p'*40,
                                   transport=httpx.MockTransport(self.handle))

    async def handle(self, message):
        path = message.url.path
        self.calls.append(path)
        assert message.method == 'POST' and message.headers['Authorization'] == 'Bearer synthetic'
        if path == SESSION:
            assert message.headers['X-Service-Key'] == 'c'*40
            expiry = datetime.now(timezone.utc)+timedelta(hours=1)
            return httpx.Response(200, json={'account_id': ACCOUNT, 'session_id': str(uuid4()),
                'credential_expires_at': expiry.isoformat(), 'observed_at': NOW.isoformat()})
        assert message.headers['X-Service-Key'] == 's'*40
        read = (await Access().own('x', ORG, None)).decision.model_dump()
        if path == SINGLE:
            assert json.loads(message.content) == {'permission': 'leave.request.own.read',
                                                  'authorization_scope': {'kind': 'organization', 'org_id': ORG}}
            return httpx.Response(200, json=read)
        assert path == COMBINED and json.loads(message.content) == {'org_id': ORG}
        if self.status != 200:
            return httpx.Response(self.status, json={'error_id': self.error_id, 'error': 'safe', 'details': {}})
        manage = {**read, 'permission': 'leave.request.own.manage', 'decision_id': str(uuid4())}
        value = {'read': read, 'manage': manage if self.manage else None}
        if self.alter:
            self.alter(value)
        return httpx.Response(200, json=value)


@pytest.mark.parametrize('manage', [True, False])
def test_preparation_uses_session_then_one_combined_decision_before_people(manage):
    wire = AccessWire(manage)

    class OrderedPeople(People):
        async def read(self, *args):
            assert wire.calls == [SESSION, COMBINED]
            return await super().read(*args)

    people, config = OrderedPeople(), Config()
    response = request(wire.client, people, config)
    assert response.status_code == 200
    assert wire.calls == [SESSION, COMBINED]
    assert response.json()['editability'] == ({'status': 'editable'} if manage else
                                              {'status': 'read_only', 'reason': 'permission_missing'})
    assert people.calls == ([None, '2026-11-08'] if manage else [None])
    assert bool(config.calls) == manage


@pytest.mark.parametrize('status,owner_error,leave_status,leave_error', [
    (403, 'access_denied', 403, 'access_denied'),
    (503, 'authorization_unavailable', 503, 'authorization_unavailable'),
    (403, 'service_access_denied', 503, 'dependency_unavailable'),
])
def test_combined_failure_stops_before_people_and_protected_data(status, owner_error, leave_status, leave_error):
    wire, people, config = AccessWire(status=status, error_id=owner_error), People(), Config()
    response = request(wire.client, people, config)
    assert (response.status_code, response.json()['error_id']) == (leave_status, leave_error)
    assert wire.calls == [SESSION, COMBINED]
    assert not people.calls and not config.calls and 'employment_id' not in response.text


@pytest.mark.parametrize('which,field,value', [
    ('read', 'account_id', str(uuid4())),
    ('read', 'permission', 'leave.request.own.manage'),
    ('manage', 'account_id', str(uuid4())),
    ('manage', 'actor_id', str(uuid4())),
    ('manage', 'person_id', str(uuid4())),
    ('manage', 'membership_id', '20'),
    ('manage', 'authorization_scope', {'kind': 'organization', 'org_id': str(uuid4())}),
    ('manage', 'resource_scope', {'kind': 'own', 'person_id': str(uuid4())}),
    ('manage', 'permission', 'leave.request.own.read'),
])
def test_wrong_nested_binding_never_reaches_people(which, field, value):
    wire = AccessWire(alter=lambda body: body[which].update({field: value}))
    people, config = People(), Config()
    response = request(wire.client, people, config)
    assert (response.status_code, response.json()['error_id']) == (503, 'authorization_unavailable')
    assert wire.calls == [SESSION, COMBINED] and not people.calls and not config.calls


@pytest.mark.parametrize('alter', [
    lambda body: body.pop('manage'),
    lambda body: body.update(read=None),
    lambda body: body.update(manage={}),
    lambda body: body.update(extra=True),
])
def test_combined_requires_closed_shape_and_explicit_nullable_manage(alter):
    wire, people = AccessWire(alter=alter), People()
    response = request(wire.client, people)
    assert (response.status_code, response.json()['error_id']) == (503, 'authorization_unavailable')
    assert wire.calls == [SESSION, COMBINED] and not people.calls


def test_choices_read_path_still_uses_current_session_and_single_read():
    wire = AccessWire()
    context = asyncio.run(wire.client.own_read('Bearer synthetic', ORG, Budget()))
    assert context.decision.permission == 'leave.request.own.read' and context.manage_decision is None
    assert wire.calls == [SESSION, SINGLE]

requires_composed_opening = pytest.mark.skipif(
    '/v1/organizations/{org_id}/drafts/{draft_id}/editor' not in create_app(environment={}).openapi()['paths'],
    reason='Composed editor opening is an optional scaffold profile',
)

@requires_composed_opening
@pytest.mark.parametrize('status,error_id,manage', [
    (200, None, False), (403, 'access_denied', False), (503, 'authorization_unavailable', False),
])
def test_editor_open_uses_combined_authority_before_protected_reads(status, error_id, manage):
    from test_editor_opening import Store, Choices, request as open_request
    wire = AccessWire(manage, status, error_id)
    store, people, choices = Store(), People(), Choices()
    response = open_request(store=store, choices=choices, access=wire.client, people=people)
    assert response.status_code == status and wire.calls == [SESSION, COMBINED]
    if status == 200:
        assert response.json()['draft']['editability'] == {'status': 'read_only', 'reason': 'permission_missing'}
        assert people.calls == [None] and len(store.calls) == len(choices.calls) == 1
    else:
        assert response.json()['error_id'] == error_id
        assert not store.calls and not people.calls and not choices.calls


OTHER_PERSON = str(uuid4())


@requires_composed_opening
@pytest.mark.parametrize('manage,alter', [
    (False, lambda body: body['read'].update(account_id=str(uuid4()))),
    (False, lambda body: body['read'].update(authorization_scope={
        'kind': 'organization', 'org_id': str(uuid4()),
    })),
    (True, lambda body: body['manage'].update(
        person_id=OTHER_PERSON, resource_scope={'kind': 'own', 'person_id': OTHER_PERSON},
    )),
    (True, lambda body: body['manage'].update(decision_id=body['read']['decision_id'])),
    (False, lambda body: body['read'].update(checked_at='2026-11-07\x0023:30:00Z')),
    (True, lambda body: body['manage'].update(checked_at='2026-11-07 23:30:00Z')),
], ids=['read-only-account', 'read-only-organization', 'different-people',
        'duplicate-decision-id', 'read-timestamp', 'manage-timestamp'])
def test_editor_open_rejects_malformed_or_mismatched_combined_authority(manage, alter):
    from test_editor_opening import Store, Choices, request as open_request
    wire = AccessWire(manage, alter=alter)
    store, people, choices = Store(), People(), Choices()
    response = open_request(store=store, choices=choices, access=wire.client, people=people)
    assert response.status_code == 503
    assert response.json()['error_id'] == 'authorization_unavailable'
    assert wire.calls == [SESSION, COMBINED]
    assert not store.calls and not people.calls and not choices.calls


@requires_composed_opening
def test_save_and_reopen_prepare_current_authority_and_read_committed_input():
    from drafts import SaveCommitted, SaveResult, empty_input, evidence
    from test_editor_opening import Store, Choices, DRAFT, TYPE
    wire_decisions = []
    wire = AccessWire(alter=wire_decisions.append)
    decisions = []
    save_evidence = []

    class SavedStore(Store):
        async def save(self, prepared, budget, draft, command, configuration, clock):
            decisions.append(prepared.authority.manage_decision)
            save_evidence.append(evidence(prepared))
            self.saved = command.input
            return SaveCommitted(operation_id=command.operation_id, status='committed',
                result=SaveResult(command='save', draft_id=draft, revision='8', scope_generation='3', disposition='saved'))

        async def editor(self, prepared, budget, draft):
            decisions.append(prepared.authority.decision)
            result, summary = await super().editor(prepared, budget, draft)
            result = result.model_copy(update={'input': self.saved, 'revision': '8'})
            return result, {**summary, 'active_draft': {'draft_id': draft, 'revision': '8'}}

    async def run():
        store = SavedStore()
        app = create_app(repository=object(), access=wire.client, environment={}, people=People(),
            configuration=Config(), clock=lambda:NOW, drafts=store, choices=Choices())
        root = f'/v1/organizations/{ORG}/drafts/{DRAFT}'
        content = {**empty_input(), 'leave_type_id': TYPE, 'note': 'exact saved input'}
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='http://leave',
                                     headers={'Authorization': 'Bearer synthetic'}) as client:
            saved = await client.put(root+'/input', json={'input': content, 'operation_id': str(uuid4()), 'expected_revision': '7'})
            assert saved.status_code == 200 and saved.json()['result']['revision'] == '8'
            wire.manage = False
            opened = await client.get(root+'/editor')
            assert opened.status_code == 200
            assert opened.json()['draft']['input'] == content
            assert opened.json()['draft']['editability'] == {'status': 'read_only', 'reason': 'permission_missing'}

    asyncio.run(run())
    assert wire.calls == [SESSION, COMBINED, SESSION, COMBINED]
    assert [decision.permission for decision in decisions] == ['leave.request.own.manage', 'leave.request.own.read']
    assert save_evidence[0]['decision_id'] == wire_decisions[0]['manage']['decision_id']
    assert save_evidence[0]['decision_id'] != wire_decisions[0]['read']['decision_id']


def test_save_restarted_preparation_rechecks_session_and_combined_before_store():
    from drafts import DraftFailure
    from test_draft_input import request as save_request
    wire = AccessWire()

    class RetryStore:
        def __init__(self):
            self.calls = 0

        async def save(self, *args):
            self.calls += 1
            wire.status, wire.error_id = 403, 'access_denied'
            raise DraftFailure(409, 'leave.draft_preparation_changed')

    store = RetryStore()
    response = save_request(store=store, access=wire.client)
    assert (response.status_code, response.json()['error_id']) == (403, 'access_denied')
    assert wire.calls == [SESSION, COMBINED, SESSION, COMBINED]
    assert store.calls == 1
