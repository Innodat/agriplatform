"""Leave shell admission is current organization capability, independent of People setup."""
from test_capability_check import fixture, ACCOUNT, ACTOR, ORG
import pytest

def request(fixture, **changes):
    values=dict(json={'org_id':str(ORG)},headers={'Authorization':'Bearer synthetic','X-Service-Key':'synthetic-leave'})
    values.update(changes)
    return fixture[0].post('/v2/organizations/entry',**values)

def test_leave_entry_without_person_preserves_verified_evidence(fixture):
    fixture[1].row['person_id']=None
    r=request(fixture)
    assert r.status_code==200,r.text
    value=r.json()
    assert value['permission']=='leave.request.own.read'
    assert value['account_id']==str(ACCOUNT) and value['actor_id']==str(ACTOR)
    assert value['membership_id']=='19' and value['resource_scope']=={'kind':'organization','org_id':str(ORG)}
    assert value['decision_id'] and value['checked_at'] and 'person_id' not in value
    assert r.headers['cache-control']=='private, no-store'
    # Employee commands retain their separate setup requirement.
    r=fixture[0].post('/v2/check',json={'permission':'leave.request.own.read','authorization_scope':{'kind':'organization','org_id':str(ORG)}},headers={'Authorization':'Bearer synthetic','X-Service-Key':'synthetic-leave'})
    assert r.status_code==409 and r.json()['error_id']=='identity.person_link_required'

@pytest.mark.parametrize('raw',['{}','{"org_id":"'+str(ORG)+'","permission":"leave.request.own.manage"}','{"org_id":"'+str(ORG)+'","org_id":"'+str(ORG)+'"}','{"org_id":"00000000-0000-0000-0000-000000000000"}'])
def test_closed_entry_input_precedes_provider(fixture,raw):
    r=request(fixture,content=raw,json=None)
    assert r.status_code==422 and not fixture[2] and not fixture[1].calls

@pytest.mark.parametrize('caller',['reference','pts','people','unknown'])
def test_other_callers_denied_before_io(fixture,caller):
    r=request(fixture,headers={'Authorization':'Bearer synthetic','X-Service-Key':'synthetic-'+caller})
    assert r.status_code==403 and not fixture[2] and not fixture[1].calls

def test_revocation_and_malformed_owner_result_fail_closed(fixture):
    fixture[1].row=None
    assert request(fixture).status_code==403
    fixture[1].row={'account_id':ACCOUNT,'actor_id':ACTOR,'org_id':ORG,'membership_id':0,'person_id':None}
    assert request(fixture).status_code==503


def test_entry_openapi_keeps_fixed_permission_and_closed_org_only_input(fixture):
    schema=fixture[0].app.openapi()
    assert schema['components']['schemas']['OrganizationEntryDecision']['properties']['permission']['const']=='leave.request.own.read'
    body=schema['paths']['/v2/organizations/entry']['post']['requestBody']['content']['application/json']['schema']
    assert body['additionalProperties'] is False and set(body['properties'])=={'org_id'}
