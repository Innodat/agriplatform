"""Optional Identity session inputs must close before release activation."""
import importlib.util
import json
from pathlib import Path
import pytest

ROOT=Path(__file__).resolve().parents[3]
spec=importlib.util.spec_from_file_location('session_release', ROOT/'platform/deployment/release.py')
release=importlib.util.module_from_spec(spec);spec.loader.exec_module(release)
FEATURE={'enabled_env':'PTS_CURRENT_SESSION_SERVICE_KEY',
 'required_env':['PTS_CURRENT_SESSION_SERVICE_KEY','IDENTITY_CURRENT_SESSION_DATABASE_URL','IDENTITY_CURRENT_SESSION_AUTH_URL','IDENTITY_CURRENT_SESSION_ISSUER','IDENTITY_CURRENT_SESSION_AUDIENCE','IDENTITY_CURRENT_SESSION_POLICY','SUPABASE_ANON_KEY'],
 'optional_env':['PTS_CURRENT_SESSION_PREVIOUS_SERVICE_KEY'],
 'database_roles':{'IDENTITY_CURRENT_SESSION_DATABASE_URL':'identity_current_session_runtime'}}


def manifest():
 value=json.loads((ROOT/'services/access/deployment/manifest.json').read_text())
 value['current_session']=FEATURE
 return value


def test_absent_session_preserves_previous_release_contract():
 value=manifest()
 required,roles=release.runtime_contract(value,value['smoke_env'],ROOT)
 assert required==set(value['required_env']) and roles==value['database_roles']


@pytest.mark.parametrize('extra',[{'PTS_CURRENT_SESSION_SERVICE_KEY':'synthetic'},
 {'PTS_CURRENT_SESSION_PREVIOUS_SERVICE_KEY':'previous-synthetic'},
 {'IDENTITY_CURRENT_SESSION_POLICY':'supabase-auth-2.197.0-default'}])
def test_partial_session_configuration_blocks_release(extra):
 value=manifest()
 with pytest.raises(ValueError):release.runtime_contract(value,{**value['smoke_env'],**extra},ROOT)


def test_complete_session_inputs_add_dedicated_runtime_authority():
 value=manifest();values={**value['smoke_env'],**{key:'synthetic' for key in FEATURE['required_env']}}
 values['IDENTITY_CURRENT_SESSION_POLICY']='supabase-auth-2.197.0-default'
 required,roles=release.runtime_contract(value,values,ROOT)
 assert set(FEATURE['required_env'])<=required
 assert roles['IDENTITY_CURRENT_SESSION_DATABASE_URL']=='identity_current_session_runtime'
 values['IDENTITY_CURRENT_SESSION_POLICY']='unsupported'
 with pytest.raises(ValueError):release.runtime_contract(value,values,ROOT)


def test_leave_only_session_configuration_never_requires_pts_key():
 value=json.loads((ROOT/'services/access/deployment/manifest.json').read_text())
 fields=value['leave_current_session']['required_env']
 values=value['smoke_env']|{key:'synthetic' for key in fields}
 values['IDENTITY_CURRENT_SESSION_POLICY']='supabase-auth-2.197.0-default'
 required,roles=release.runtime_contract(value,values,ROOT)
 assert 'LEAVE_CURRENT_SESSION_SERVICE_KEY' in required
 assert 'PTS_CURRENT_SESSION_SERVICE_KEY' not in required
 assert roles['IDENTITY_CURRENT_SESSION_DATABASE_URL']=='identity_current_session_runtime'
 del values['LEAVE_CURRENT_SESSION_SERVICE_KEY']
 with pytest.raises(ValueError):release.runtime_contract(value,values,ROOT)
