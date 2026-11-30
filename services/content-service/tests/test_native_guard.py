from pathlib import Path
from uuid import uuid4
import pytest
import qualify_owned


def fixture():
    cases={}
    for name in ('clean','previous','native','failure'):
        database='crr_88a737ddad7b_12345678'
        cases[name]={'database':database,'urls':{role:'postgresql://'+role+':fixture@127.0.0.1:55582/'+database for role in ('content_migrator','content_runtime','content_operator')}}
    return {'cases':cases}


def test_native_binding_requires_scratch_name_role_host_port_and_database(monkeypatch):
    monkeypatch.setattr(qualify_owned,'guard',lambda:None)
    qualify_owned.validate_fixture(fixture())
    for fault in ('database','host','port','role','query','target'):
        doc=fixture();case=doc['cases']['native']
        if fault=='database':case['database']='other_app'
        else:
            url=case['urls']['content_runtime']
            case['urls']['content_runtime']={'host':url.replace('127.0.0.1','localhost'),'port':url.replace('55582','55482'),'role':url.replace('content_runtime:','postgres:'),'query':url+'?options=unsafe','target':url.replace('/crr_88a737ddad7b_12345678','/other_app')}[fault]
        with pytest.raises(ValueError):qualify_owned.validate_fixture(doc)


def test_occupied_fixture_rejected_before_native_target_or_mutation(monkeypatch,tmp_path):
    path=tmp_path/'fixture.json';path.write_text('retained')
    monkeypatch.setattr(qualify_owned,'guard',lambda:pytest.fail('native target touched before occupied-output rejection'))
    with pytest.raises(ValueError):qualify_owned.prepare({},path,tmp_path/'private-admin.json')
    assert path.read_text()=='retained'


def test_bad_admin_binding_rejected_before_connection_or_output(monkeypatch,tmp_path):
    import json
    monkeypatch.setattr(qualify_owned,'guard',lambda:None)
    monkeypatch.setattr(qualify_owned.psycopg,'connect',lambda *a,**k:pytest.fail('connection before admin binding'))
    admin=tmp_path/'admin.json';admin.write_text(json.dumps({'admin_url':'postgresql://postgres:secret@127.0.0.1:55482/postgres'}));admin.chmod(0o600)
    output=tmp_path/'fixture.json'
    with pytest.raises(ValueError,match='native_admin_binding_invalid'):
        qualify_owned.prepare({'roles':{}},output,admin)
    assert not output.exists()


def test_uncreatable_fixture_reserved_before_connection(monkeypatch,tmp_path):
    import json
    monkeypatch.setattr(qualify_owned,'guard',lambda:None)
    monkeypatch.setattr(qualify_owned.psycopg,'connect',lambda *a,**k:pytest.fail('connection before reserving output'))
    admin=tmp_path/'admin.json';admin.write_text(json.dumps({'admin_url':'postgresql://postgres:secret@127.0.0.1:55582/postgres'}));admin.chmod(0o600)
    output=tmp_path/'absent'/'fixture.json'
    with pytest.raises(OSError):qualify_owned.prepare({'roles':{}},output,admin)


def test_prepare_reserves_output_and_journals_failure(monkeypatch,tmp_path):
    import json
    monkeypatch.setattr(qualify_owned,'guard',lambda:None)
    admin=tmp_path/'admin.json';admin.write_text(json.dumps({'admin_url':'postgresql://postgres:secret@127.0.0.1:55582/postgres'}));admin.chmod(0o600)
    output=tmp_path/'fixture.json'
    def fail(*args,**kwargs):
        assert output.is_file(), 'output must be durable before mutation'
        assert json.loads(output.read_text())['complete'] is False
        raise RuntimeError('sensitive provider sentinel')
    monkeypatch.setattr(qualify_owned.psycopg,'connect',fail)
    with pytest.raises(RuntimeError):qualify_owned.prepare({'roles':{}},output,admin)
    assert 'sensitive' not in output.read_text()
    assert Path(str(output)+'.journal').exists()


def test_incomplete_fixture_is_never_usable(monkeypatch):
    monkeypatch.setattr(qualify_owned,'guard',lambda:None)
    qualify_owned.validate_fixture(fixture()|{'complete':True})
    with pytest.raises(ValueError):qualify_owned.validate_fixture(fixture()|{'complete':False})
