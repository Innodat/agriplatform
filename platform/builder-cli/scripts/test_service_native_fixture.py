"""Fail before Docker/SQL for hostile acceptance-adapter metadata and URL inputs."""
import json
from pathlib import Path
import pytest
from service_native_fixture import load_fixture
ROOT=Path(__file__).resolve().parents[3]
OWNER='fixture_owner'

def fixture():
    return {'target_id':'leave-local','run_id':'88a737dd-ad7b-429a-a83c-5d103716d659',
            'owner_id':OWNER,'native_target':'platform/deployment/environments/leave-local.json',
            'foreign_schema':'fixture_foreign',**{kind:f'postgresql+psycopg://{OWNER}_{kind}:synthetic@127.0.0.1:55582/postgres' for kind in ('migrator','runtime','operator')}}

@pytest.mark.parametrize('field,value',[
 ('runtime','postgresql+psycopg://fixture_owner_runtime:synthetic@localhost:55582/postgres'),
 ('target_id','kdg-local'),('owner_id','foreign_owner'),('run_id','foreign'),
 ('native_target','platform/deployment/environments/kdg-local.json'),
 ('migrator','postgresql+psycopg://fixture_owner_migrator:synthetic@production.invalid:55582/postgres'),
 ('runtime','postgresql+psycopg://fixture_owner_runtime:synthetic@localhost:55482/postgres'),
 ('operator','postgresql+psycopg://fixture_owner_migrator:synthetic@localhost:55582/postgres'),
 ('migrator','postgresql+psycopg://fixture_owner_migrator:synthetic@localhost:55582/production'),
 ('runtime','postgresql+psycopg://fixture_owner_runtime:synthetic@localhost:55582/postgres?host=production.invalid'),
 ('foreign_schema','unsafe;sql')])
def test_foreign_fixture_refuses_before_native_observation(tmp_path,monkeypatch,field,value):
    import sys
    sys.path.insert(0,str(ROOT/'platform/deployment'))
    import native_cli
    observed=[]
    def forbidden(*args,**kwargs):
        observed.append('unsafe_native_observation')
        raise AssertionError('unsafe_fixture_reached_docker')
    monkeypatch.setattr(native_cli,'check_run',forbidden)
    content=fixture();content[field]=value
    path=tmp_path/'fixture.json';path.write_text(json.dumps(content));path.chmod(0o600)
    with pytest.raises(ValueError,match='^service_native_fixture_invalid$'):
        load_fixture(path,OWNER,ROOT)
    assert observed==[]

def test_fixture_requires_private_regular_nonsymlink_file(tmp_path):
    path=tmp_path/'fixture.json';path.write_text(json.dumps(fixture()));path.chmod(0o644)
    with pytest.raises(ValueError,match='^service_native_fixture_invalid$'):load_fixture(path,OWNER,ROOT)
    path.chmod(0o600);link=tmp_path/'link.json';link.symlink_to(path)
    with pytest.raises(ValueError,match='^service_native_fixture_invalid$'):load_fixture(link,OWNER,ROOT)
