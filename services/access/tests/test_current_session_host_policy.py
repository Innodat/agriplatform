"""Injected optional owner mappings cannot replace real host credential custody."""
import asyncio
from pathlib import Path
import sys

import httpx
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import main
from actor_display_http import ACTIVE as DISPLAY, PREVIOUS as DISPLAY_PREVIOUS, ORG
from actor_display_runtime import SETTINGS as DISPLAY_SETTINGS, DATABASE as DISPLAY_DATABASE
from current_session_http import ACTIVE as SESSION, PREVIOUS as SESSION_PREVIOUS
from current_session_runtime import SETTINGS as SESSION_SETTINGS, DATABASE, AUTH_URL, ISSUER, AUDIENCE, POLICY

KEY='synthetic-current-host-collision-key-0001'
OTHER='synthetic-other-owner-credential-000001'
PREVIOUS='synthetic-previous-owner-credential-001'

@pytest.fixture(autouse=True)
def clean(monkeypatch):
    import os
    for name in tuple(os.environ):
        if name.endswith('_SERVICE_KEY') or name in (*DISPLAY_SETTINGS,*SESSION_SETTINGS) or name.startswith('STUDIES_'):
            monkeypatch.delenv(name,raising=False)
    monkeypatch.setenv('SUPABASE_ANON_KEY','synthetic-public-key')


def configuration(feature,key=KEY):
    if feature=='display':return {DISPLAY:key,ORG:'33333333-3333-4333-8333-333333333333',DISPLAY_DATABASE:'host=127.0.0.1 port=9 dbname=fixture user=identity_actor_display_runtime password=synthetic'}
    return {'SUPABASE_ANON_KEY':'synthetic-public-key',SESSION:key,DATABASE:'host=127.0.0.1 port=9 dbname=fixture user=identity_current_session_runtime password=synthetic',AUTH_URL:'http://127.0.0.1:9',ISSUER:'https://fixture.invalid/auth/v1',AUDIENCE:'authenticated',POLICY:'supabase-auth-2.197.0-default'}


def app(display=None,session=None):
    return main.create_app(db=object(),capability_db=object(),actor_display_configuration=display,current_session_configuration=session)


@pytest.mark.parametrize('feature',['session','display'])
@pytest.mark.parametrize('previous',[False,True])
@pytest.mark.parametrize('override',['same_mapping','other_mapping'])
def test_real_host_active_and_previous_collisions_cannot_be_hidden(monkeypatch,feature,previous,override):
    monkeypatch.setenv('KDG_SERVICE_KEY',KEY)
    monkeypatch.setenv('KDG_ORG_ID','33333333-3333-4333-8333-333333333333')
    selected=configuration(feature,OTHER if previous else KEY)
    if previous:selected[SESSION_PREVIOUS if feature=='session' else DISPLAY_PREVIOUS]=KEY
    other={}
    (selected if override=='same_mapping' else other)['KDG_SERVICE_KEY']=OTHER
    with pytest.raises(RuntimeError,match='^'+('current_session_configuration_invalid' if feature=='session' else 'actor_display_configuration_invalid')+'$'):
        app(other if feature=='session' else selected,selected if feature=='session' else other)


@pytest.mark.parametrize('previous',[False,True])
@pytest.mark.parametrize('injected_feature',['session','display'])
def test_actual_other_owner_key_cannot_be_hidden_by_unrelated_override(monkeypatch,previous,injected_feature):
    ambient_feature='display' if injected_feature=='session' else 'session'
    for name,value in configuration(ambient_feature).items():monkeypatch.setenv(name,value)
    selected=configuration(injected_feature,OTHER if previous else KEY)
    if previous:selected[SESSION_PREVIOUS if injected_feature=='session' else DISPLAY_PREVIOUS]=KEY
    selected[DISPLAY if injected_feature=='session' else SESSION]=PREVIOUS
    with pytest.raises(RuntimeError,match='configuration_invalid'):
        app(None if injected_feature=='session' else selected,selected if injected_feature=='session' else None)


@pytest.mark.parametrize('disabled_feature',['session','display'])
def test_independently_disabled_policy_does_not_import_ambient_keys(monkeypatch,disabled_feature):
    for name,value in configuration(disabled_feature).items():monkeypatch.setenv(name,value)
    owner=app(configuration('display') if disabled_feature=='session' else {},{} if disabled_feature=='session' else configuration('session'))
    async def request():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=owner),base_url='http://owner') as client:
            return await client.post('/v2/identity/current-session' if disabled_feature=='session' else '/v2/identity/actor-displays',headers={'X-Service-Key':KEY,'Authorization':'Bearer synthetic'} if disabled_feature=='session' else {'X-Service-Key':KEY})
    assert asyncio.run(request()).status_code==403


def test_complete_injected_owners_construct_without_io():
    assert app(configuration('display'),configuration('session',OTHER))
