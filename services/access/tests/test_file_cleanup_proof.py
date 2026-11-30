"""Cleanup-only evidence never substitutes for a live current-session check."""
import asyncio
from hashlib import sha256
from pathlib import Path
import sys
import time
from uuid import UUID

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from current_session_contract import Credential, SessionFailure
from current_session_http import create_app

KEY = 'synthetic-pts-current-session-key-0000001'
ACCOUNT = UUID('33333333-3333-4333-8333-333333333333')
SESSION = UUID('55555555-5555-4555-8555-555555555555')


class Owner:
    def __init__(self): self.present = True; self.eligible = True; self.outage = False; self.receipts = {}; self.calls = []
    async def verify(self, bearer, deadline):
        self.calls.append('provider')
        if self.outage: raise SessionFailure(503)
        if bearer != 'original' or self.expired: raise SessionFailure(401)
        return Credential(ACCOUNT, SESSION, int(time.time()) + 60)
    expired = False
    async def current(self, account, session, deadline): return self.present and self.eligible
    async def prepare(self, credential, digest, deadline):
        assert (credential.account_id, credential.session_id) == (ACCOUNT, SESSION)
        if not self.present or not self.eligible: return False
        self.receipts[digest] = (ACCOUNT, SESSION)
        return True
    async def check(self, digest, deadline):
        self.calls.append('native-cleanup')
        if self.outage: raise RuntimeError('synthetic-native-unavailable')
        pair = self.receipts.get(digest)
        return (*pair, self.present) if pair else None


def request(owner, path, bearer='original', **kwargs):
    app = create_app({'PTS_CURRENT_SESSION_SERVICE_KEY': KEY}, owner.verify, owner.current, cleanup=owner)
    async def run():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url='https://identity.test') as client:
            return await client.post(path, headers={'Authorization': 'Bearer ' + bearer, 'X-Service-Key': KEY}, **kwargs)
    return asyncio.run(run())


def test_original_receipt_survives_expiry_revocation_and_account_ineligibility_only_for_cleanup():
    owner = Owner()
    prepared = request(owner, '/v2/identity/file-cleanup/prepare')
    assert prepared.status_code == 200
    assert owner.receipts == {sha256(b'original').hexdigest(): (ACCOUNT, SESSION)}
    owner.expired = True; owner.eligible = False
    proof = request(owner, '/v2/identity/file-cleanup/check')
    assert proof.status_code == 200 and proof.json()['provider_session'] == 'present'
    assert request(owner, '/v2/identity/current-session').status_code == 401
    assert request(owner, '/v2/identity/file-cleanup/prepare').status_code == 401
    owner.present = False
    for _ in range(2):
        proof = request(owner, '/v2/identity/file-cleanup/check')
        assert proof.status_code == 200 and proof.json()['provider_session'] == 'absent'
        assert proof.json()['account_id'] == str(ACCOUNT) and proof.json()['session_id'] == str(SESSION)


def test_missing_or_arbitrary_receipts_and_selectors_never_claim_cleanup():
    owner = Owner()
    assert request(owner, '/v2/identity/file-cleanup/check').status_code == 401
    assert request(owner, '/v2/identity/file-cleanup/prepare', 'arbitrary').status_code == 401
    assert request(owner, '/v2/identity/file-cleanup/prepare').status_code == 200
    assert request(owner, '/v2/identity/file-cleanup/check', 'arbitrary').status_code == 401
    for path in ('prepare', 'check'):
        assert request(owner, '/v2/identity/file-cleanup/' + path, json={'account_id': str(ACCOUNT)}).status_code == 422
        assert request(owner, '/v2/identity/file-cleanup/' + path + '?session_id=' + str(SESSION)).status_code == 422


def test_cleanup_outage_remains_distinct_and_retry_uses_same_original_receipt():
    owner = Owner(); assert request(owner, '/v2/identity/file-cleanup/prepare').status_code == 200
    owner.expired = True; owner.outage = True
    response = request(owner, '/v2/identity/file-cleanup/check')
    assert response.status_code == 503 and response.json()['error_id'] == 'identity.current_session_unavailable'
    owner.outage = False; owner.present = False
    assert request(owner, '/v2/identity/file-cleanup/check').json()['provider_session'] == 'absent'
