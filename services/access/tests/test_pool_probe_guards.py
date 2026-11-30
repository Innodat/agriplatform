"""Refusal tests only: these mocks establish no PostgreSQL pool witness."""
from pathlib import Path
import sys
from uuid import uuid4
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_pool_bounds as probe


def fixture():
    nonce = uuid4().hex
    database = 'apb_88a737ddad7b_' + nonce
    return dict(schema_version=1, run_id=probe.RUN, nonce=nonce, database=database,
                template='pep_88a737ddad7b_637fdaa0',
                runtime_url=f'postgresql+psycopg://access_runtime:synthetic@127.0.0.1:55582/{database}',
                admin_url=f'postgresql://supabase_admin:synthetic@127.0.0.1:55582/{database}')


@pytest.mark.parametrize('defect', ['database', 'nonce', 'runtime_role', 'admin_role', 'host', 'port', 'options', 'run', 'template'])
def test_foreign_binding_refused_before_native_guard_or_connection(monkeypatch, defect):
    value = fixture()
    if defect == 'database': value['database'] = 'foreign'
    elif defect == 'nonce': value['nonce'] = uuid4().hex
    elif defect == 'runtime_role': value['runtime_url'] = value['runtime_url'].replace('access_runtime:', 'supabase_admin:')
    elif defect == 'admin_role': value['admin_url'] = value['admin_url'].replace('supabase_admin:', 'postgres:')
    elif defect == 'host': value['runtime_url'] = value['runtime_url'].replace('127.0.0.1', 'localhost')
    elif defect == 'port': value['runtime_url'] = value['runtime_url'].replace('55582', '5432')
    elif defect == 'options': value['runtime_url'] += '?options=-csearch_path=public'
    elif defect == 'run': value['run_id'] = str(uuid4())
    elif defect == 'template': value['template'] = 'ids_88a737ddad7b_borrowed'
    monkeypatch.setattr(probe, 'native_guard', lambda: pytest.fail('invalid binding reached native guard'))
    with pytest.raises(ValueError, match='pool_probe_binding_invalid'):
        probe.validate_fixture(value, value['nonce'])


def test_expected_nonce_is_independently_bound(monkeypatch):
    value = fixture()
    monkeypatch.setattr(probe, 'native_guard', lambda: pytest.fail('wrong nonce reached guard'))
    with pytest.raises(ValueError, match='pool_probe_binding_invalid'):
        probe.validate_fixture(value, uuid4().hex)


def test_native_target_refusal_precedes_engine_creation(monkeypatch):
    value = fixture()
    def refuse(): raise ValueError('native_target_invalid')
    monkeypatch.setattr(probe, 'native_guard', refuse)
    monkeypatch.setattr(probe, 'create_async_engine', lambda *a, **k: pytest.fail('engine before guard'))
    with pytest.raises(ValueError, match='native_target_invalid'):
        probe.make_engine(value, value['nonce'])


def test_exact_native_binding_passes_without_opening_connection(monkeypatch):
    value = fixture()
    monkeypatch.setattr(probe, 'native_guard', lambda: ('target', 'path'))
    assert probe.validate_fixture(value, value['nonce']) == value
