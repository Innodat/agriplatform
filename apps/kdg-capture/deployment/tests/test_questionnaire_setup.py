"""Closed owner envelopes and explicit local credential selection."""
from copy import deepcopy
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlencode
from uuid import uuid4

import pytest


source = Path(__file__).resolve().parents[1] / 'questionnaire_setup.py'
spec = importlib.util.spec_from_file_location('kdg_questionnaire_setup_cli', source)
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


@pytest.fixture
def envelope():
    definition = setup.initial_definition([str(uuid4()) for _ in range(4)]).model_dump(mode='json')
    return {'command': setup.COMMAND, 'schema_version': 1, 'operation_id': str(uuid4()),
            'scope': {'kind': 'organization', 'org_id': str(uuid4())},
            'reason_code': 'synthetic_fixture', 'payload': {'questionnaire_id': str(uuid4()),
                'version_id': str(uuid4()), 'expected_absent': True, 'definition': definition}}


def parse(document):
    return setup.parse_command(json.dumps(document).encode())


@pytest.mark.parametrize('field,value', (('schema_version', True), ('schema_version', 1.0),
    ('command', 'questionnaire.publish'), ('actor_id', 'secret'), ('evidence_ref', 'https://secret'),
    ('evidence_ref', 'secret\n'), ('evidence_ref', 'x' * 257), ('evidence_ref', '\ud800'),
    ('reason_code', 'unknown'), ('operation_id', '00000000-0000-0000-0000-000000000000'),
    ('scope', {'kind': 'platform'})))
def test_envelope_is_closed(envelope, field, value):
    with pytest.raises(setup.SetupError, match='^command_invalid$'):
        parse({**envelope, field: value})


@pytest.mark.parametrize('case', ('false', 'numeric', 'field', 'label', 'question_id', 'order', 'definition_schema'))
def test_payload_requires_exact_initial_definition(envelope, case):
    payload = envelope['payload']
    questions = payload['definition']['questions']
    if case in ('false', 'numeric'):
        payload['expected_absent'] = False if case == 'false' else 1
    elif case == 'field':
        payload['executor_actor_id'] = str(uuid4())
    elif case == 'label':
        questions[0]['label'] += ' '
    elif case == 'question_id':
        questions[1]['id'] = questions[0]['id']
    elif case == 'order':
        questions.reverse()
    else:
        payload['definition']['schema_version'] = 1.0
    with pytest.raises(setup.SetupError, match='^command_invalid$'):
        parse(envelope)


def test_canonical_optional_evidence_and_raw_input_bounds(envelope):
    explicit = {**deepcopy(envelope), 'evidence_ref': None}
    canonical = setup.canonical_command(parse(envelope))
    assert canonical == setup.canonical_command(parse(explicit))
    assert canonical == json.dumps(explicit, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
    for raw in (b'{"x":1,"x":1}', b'[' * (setup.MAX_COMMAND_BYTES + 1), b'\xff'):
        with pytest.raises(setup.SetupError, match='^command_invalid$'):
            setup.parse_command(raw)


def test_credential_ignores_other_target_roles_and_requires_private_file(tmp_path):
    path = tmp_path / 'credential'
    url = 'postgresql://kdg_capture_operator:synthetic@127.0.0.1:55431/kdg_schema_' + uuid4().hex
    path.write_text(url + '\n')
    path.chmod(0o600)
    selected = setup.connection_options(path, synthetic=True)
    assert selected['hostaddr'] == '127.0.0.1' and selected['sslmode'] == 'disable'
    assert selected['user'] == 'kdg_capture_operator' and selected['port'] == 55431

    with pytest.raises(setup.SetupError, match='^credential_invalid$'):
        setup.connection_options(path, synthetic=False)
    for wrong in (url.replace('55431', '54322'), url.replace('127.0.0.1', '192.0.2.10'),
                  url.replace('kdg_capture_operator', 'kdg_capture_runtime'), url + '?user=postgres'):
        path.write_text(wrong)
        with pytest.raises(setup.SetupError, match='^credential_invalid$'):
            setup.connection_options(path, synthetic=True)
    path.write_text(url)
    path.chmod(0o644)
    link = tmp_path / 'link'
    link.symlink_to(path)
    for item in (path, link):
        with pytest.raises(setup.SetupError, match='^credential_invalid$'):
            setup.connection_options(item, synthetic=True)


def test_arguments_do_not_echo_accidental_credential():
    result = subprocess.run([sys.executable, '-B', str(source), '--credential-file', 'fixture',
                             'postgresql://secret-canary'], capture_output=True, text=True, timeout=5)
    assert result.returncode == 1 and result.stderr == ''
    assert json.loads(result.stdout) == {'error_id': 'arguments_invalid'}


def test_release_uses_exact_target_role_global_address_and_ca(tmp_path, monkeypatch):
    credential = tmp_path / 'credential'
    credential.touch(mode=0o600)
    ca = tmp_path / 'fixture-ca.pem'
    subprocess.run(['openssl', 'req', '-x509', '-noenc', '-newkey', 'ec', '-pkeyopt',
                    'ec_paramgen_curve:prime256v1', '-subj', '/CN=KDG test CA', '-days', '1',
                    '-keyout', str(tmp_path / 'fixture-ca.key'), '-out', str(ca)],
                   check=True, capture_output=True, timeout=5)
    monkeypatch.setattr(setup, 'RELEASE_CA_SHA256', sha256(ca.read_bytes()).hexdigest())
    host, port, database = setup.RELEASE_TARGET
    base = f'postgresql://{setup.OPERATOR}:synthetic@{host}:{port}/{database}'
    query = {'hostaddr': '8.8.8.8', 'sslmode': 'verify-full', 'sslrootcert': str(ca)}
    credential.write_text(base + '?' + urlencode(query))
    options = setup.connection_options(credential, synthetic=False)
    assert (options['host'], options['port'], options['dbname'], options['user']) == (
        host, port, database, setup.OPERATOR)
    assert all(options[key] == value for key, value in query.items())
    for wrong_base, wrong_query in (
            (base.replace(host, 'other.example'), query), (base.replace(':5432/', ':55431/'), query),
            (base.replace('/postgres', '/restored'), query), (base.replace(setup.OPERATOR, 'kdg_capture_runtime'), query),
            (base, {**query, 'hostaddr': '127.0.0.1'}), (base, {**query, 'hostaddr': '224.1.1.1'}),
            (base, {**query, 'sslmode': 'require'})):
        credential.write_text(wrong_base + '?' + urlencode(wrong_query))
        with pytest.raises(setup.SetupError, match='^credential_invalid$'):
            setup.connection_options(credential, synthetic=False)
    ca.write_bytes(ca.read_bytes() + b'\n')
    credential.write_text(base + '?' + urlencode(query))
    with pytest.raises(setup.SetupError, match='^credential_invalid$'):
        setup.connection_options(credential, synthetic=False)
