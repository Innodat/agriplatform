"""Neutral fixture custody rejects alternate paths, malformed data and overwrite."""
import importlib.util,sys,os
from pathlib import Path
import pytest
source=Path(__file__).resolve().parents[1]/'examples/owner-fixtures/private_json.py'
spec=importlib.util.spec_from_file_location('private_fixture_support',source);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
def test_private_round_trip_and_existing_evidence_is_retained(tmp_path):
    path=tmp_path/'fixture.json';value={'selected':'synthetic','ids':['opaque']}
    module.write_new_private_json(path,value);assert module.read_private_json(path)==value
    with pytest.raises(module.FixtureError):module.write_new_private_json(path,{'replace':True})
    assert module.read_private_json(path)==value
@pytest.mark.parametrize('raw',[b'{"x":1,"x":2}',b'NaN',b'{"x":Infinity}',b'\xff',b'['*2000+b'0'+b']'*2000],ids=['duplicate','constant','infinity','encoding','depth'])
def test_invalid_json_is_safe_and_has_no_input_echo(tmp_path,raw):
    path=tmp_path/'fixture.json';path.write_bytes(raw);path.chmod(0o600)
    with pytest.raises(module.FixtureError,match='^private_fixture_invalid$'):module.read_private_json(path)
def test_private_file_custody_and_size(tmp_path):
    path=tmp_path/'fixture.json';module.write_new_private_json(path,{'sensitive':'synthetic-sentinel'})
    link=tmp_path/'symlink';link.symlink_to(path)
    with pytest.raises(module.FixtureError):module.read_private_json(link)
    hard=tmp_path/'hard';os.link(path,hard)
    with pytest.raises(module.FixtureError):module.read_private_json(path)
    hard.unlink();path.chmod(0o644)
    with pytest.raises(module.FixtureError):module.read_private_json(path)
    path.chmod(0o600)
    with pytest.raises(module.FixtureError):module.read_private_json(path,4)
