"""Focused outcome gate; no fixture guard or database mutation is executed."""
import importlib.util
from pathlib import Path
import pytest
SOURCE=Path(__file__).with_name('reference_native_fixture.py')
spec=importlib.util.spec_from_file_location('reference_native_shutdown',SOURCE);native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
@pytest.mark.parametrize('shutdown',[
    [{'forced':True,'returncode':0}],
    [{'forced':True,'returncode':-9}],
    [{'forced':False,'returncode':None}],
    [{'forced':False,'returncode':1}],
    [],
])
def test_failed_cleanup_cannot_publish_native_success(tmp_path,shutdown,monkeypatch):
    published=[];monkeypatch.setattr(native,'write_new_private_json',lambda *args:published.append(args))
    with pytest.raises(AssertionError,match='native_shutdown_unconfirmed_or_forced'):native.publish_native_proof(tmp_path,{'status':'passed','checks':[]},shutdown)
    assert published==[]

@pytest.mark.parametrize('returncode',[0,-15,143])
def test_confirmed_unforced_cleanup_publishes_native_success(tmp_path,returncode,monkeypatch,capsys):
    published=[];monkeypatch.setattr(native,'write_new_private_json',lambda *args:published.append(args))
    monkeypatch.setattr(native,'ROOT',tmp_path)
    native.publish_native_proof(tmp_path,{'status':'passed','checks':[]},[{'forced':False,'returncode':returncode}])
    assert len(published)==1 and '"status": "passed"' in capsys.readouterr().out
