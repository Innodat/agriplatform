"""Generated schema and owner wire stay synchronized and machine readable."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from main import create_app
PATH='/v1/organizations/{org_id}/employment/me'
def test_openapi_requires_both_credentials_and_declares_date():
    schema=create_app(environment={}).openapi();operation=schema['paths'][PATH]['get']
    assert operation['security']==[{'PeopleBearer':[],'PeopleConsumerKey':[]}]
    parameters={(p['in'],p['name']):p for p in operation['parameters']}
    assert parameters['path','org_id']['schema']['format']=='uuid'
    assert parameters['query','as_of_date']['schema']['format']=='date'
    assert parameters['query','as_of_date']['required'] is False

def test_effective_setup_and_period_are_closed_distinct_schemas():
    schema=create_app(environment={}).openapi()['components']['schemas']
    setup=schema['EffectiveSetup'];period=schema['EffectivePeriod']
    assert setup['additionalProperties'] is False and period['additionalProperties'] is False
    assert setup['properties']['period']['type']=='null'
    assert setup['properties']['employment_state']['const']=='setup_required'
    assert period['properties']['period']['$ref'].endswith('/Period')
    assert set(period['properties']['employment_state']['enum'])=={'current','future','ended'}
