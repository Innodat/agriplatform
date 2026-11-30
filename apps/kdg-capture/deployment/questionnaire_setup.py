"""Run the protected KDG initial questionnaire command with one explicit credential."""
import argparse
from hashlib import file_digest
from ipaddress import ip_address
import json
import os
from pathlib import Path
import re
import stat
import sys
from typing import Annotated, Literal

from pydantic import Field, StrictBool, StrictInt, field_validator, model_validator
import psycopg

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'api'))
from capture_commands import Closed, DeviceTime, Identifier
from questionnaire import QuestionnaireDefinition, _closed_object, initial_definition
from runtime_database import database_connection


COMMAND = 'questionnaire.bootstrap_initial'
OPERATOR = 'kdg_capture_operator'
RELEASE_TARGET = ('db.gjbsnxmbhxsvcblzgfts.supabase.co', 5432, 'postgres')
RELEASE_CA_SHA256 = '700723581420dd1ac98fd7e9ac529f0ef210eadcaf87fc868a3ad7d114c2f3b7'
MAX_COMMAND_BYTES = 64 * 1024
MAX_CREDENTIAL_BYTES = 4096


class SetupError(ValueError):
    """Stable operator error identifier."""


class ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise SetupError('arguments_invalid')


class Scope(Closed):
    kind: Literal['organization']
    org_id: Identifier


class Payload(Closed):
    questionnaire_id: Identifier
    version_id: Identifier
    expected_absent: StrictBool
    definition: QuestionnaireDefinition

    @model_validator(mode='after')
    def initial_publication(self):
        if not self.expected_absent or self.definition != initial_definition(
                tuple(question.id for question in self.definition.questions)):
            raise ValueError('invalid_initial_definition')
        return self


class Envelope(Closed):
    command: Literal['questionnaire.bootstrap_initial']
    schema_version: Annotated[StrictInt, Field(ge=1, le=1)]
    operation_id: Identifier
    scope: Scope
    payload: Payload
    reason_code: Literal['initial_setup', 'synthetic_fixture', 'identity_adoption', 'access_change', 'setup_correction']
    evidence_ref: Annotated[str, Field(strict=True, pattern=r'^[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}$')] | None = None

    @field_validator('evidence_ref')
    @classmethod
    def opaque_reference(cls, value):
        if value is not None and ('://' in value or '\n' in value):
            raise ValueError('invalid_evidence_reference')
        return value


class Target(Closed):
    org_id: Identifier
    questionnaire_id: Identifier
    version_id: Identifier


class Result(Closed):
    command: Literal['questionnaire.bootstrap_initial']
    target: Target
    disposition: Literal['created']
    revision: Literal['1']
    event_id: Identifier


class Receipt(Closed):
    operation_id: Identifier
    status: Literal['committed']
    command_version: Annotated[StrictInt, Field(ge=1, le=1)]
    result_version: Annotated[StrictInt, Field(ge=1, le=1)]
    committed_at: DeviceTime
    result: Result


def parse_command(raw):
    try:
        if not isinstance(raw, bytes) or len(raw) > MAX_COMMAND_BYTES:
            raise ValueError('invalid_command_size')
        return Envelope.model_validate(json.loads(raw.decode('utf-8'), object_pairs_hook=_closed_object))
    except (ValueError, TypeError, RecursionError):
        raise SetupError('command_invalid') from None


def canonical_command(command):
    # The closed model has ASCII property names, small integers, Unicode scalar
    # strings, arrays, booleans and null. Python JSON implements JCS for this subset.
    return json.dumps(command.model_dump(mode='json'), sort_keys=True, ensure_ascii=False,
                      separators=(',', ':'), allow_nan=False)


def connection_options(path, *, synthetic):
    try:
        with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb') as stream:
            info = os.fstat(stream.fileno())
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid()
                    or stat.S_IMODE(info.st_mode) not in (0o400, 0o600) or info.st_size > MAX_CREDENTIAL_BYTES):
                raise ValueError('invalid_credential_file')
            data = stream.read(MAX_CREDENTIAL_BYTES + 1)
        if len(data) > MAX_CREDENTIAL_BYTES:
            raise ValueError('invalid_credential_file')
        value = data.decode('ascii').removesuffix('\n')
        if not value or any(not 33 <= ord(character) <= 126 for character in value):
            raise ValueError('invalid_credential_file')
        url, options = database_connection(value, expected_role=OPERATOR)
        if url.username != OPERATOR or not url.port or '\x00' in (url.database or '') + (url.password or ''):
            raise ValueError('invalid_credential_role')
        if synthetic:
            if ('sslmode' in options or url.host != '127.0.0.1' or url.port in (5432, 54322, 55482)
                    or re.fullmatch(r'kdg_schema_[0-9a-f]{32}', url.database) is None):
                raise ValueError('invalid_synthetic_target')
            options.update(sslmode='disable', gssencmode='disable')
        else:
            if ((url.host, url.port, url.database) != RELEASE_TARGET
                    or options.get('sslmode') != 'verify-full'):
                raise ValueError('invalid_release_target')
            hostaddr = ip_address(options['hostaddr'])
            if not hostaddr.is_global or hostaddr.is_multicast or hostaddr.is_reserved:
                raise ValueError('invalid_release_address')
            with Path(options['sslrootcert']).open('rb') as ca:
                if file_digest(ca, 'sha256').hexdigest() != RELEASE_CA_SHA256:
                    raise ValueError('invalid_release_ca')
        return dict(options, host=url.host, user=url.username, password=url.password, dbname=url.database,
                    application_name='kdg_questionnaire_setup',
                    options='-c search_path=pg_catalog -c statement_timeout=2000 -c lock_timeout=1000 '
                            '-c transaction_timeout=3000 -c idle_in_transaction_session_timeout=3000 '
                            r'-c default_transaction_isolation=read\ committed')
    except Exception:
        # SQLAlchemy URL parsing can also raise an ArgumentError with the raw value.
        raise SetupError('credential_invalid') from None


def execute(options, command):
    encoded = canonical_command(command)
    try:
        with psycopg.connect(**options) as connection:
            row = connection.execute(
                'SELECT kdg_capture.bootstrap_initial_questionnaire(%s)', (encoded,)).fetchone()
            try:
                receipt = Receipt.model_validate(row[0])
                if (receipt.operation_id != command.operation_id or receipt.result.target != Target(
                        org_id=command.scope.org_id, questionnaire_id=command.payload.questionnaire_id,
                        version_id=command.payload.version_id)):
                    raise ValueError('receipt_mismatch')
            except (ValueError, TypeError, IndexError):
                raise SetupError('operation_verification_unavailable') from None
        return receipt
    except psycopg.Error as error:
        raise SetupError({
            '42501': 'access_denied', '22023': 'command_invalid',
            'P0002': 'operation_conflict', 'P0003': 'operation_payload_mismatch',
            'KD001': 'operation_busy',
        }.get(error.sqlstate, 'operation_unavailable')) from None


def main():
    parser = ArgumentParser()
    parser.add_argument('--credential-file', required=True)
    parser.add_argument('--synthetic', action='store_true')
    try:
        args = parser.parse_args()
        command = parse_command(sys.stdin.buffer.read(MAX_COMMAND_BYTES + 1))
        options = connection_options(args.credential_file, synthetic=args.synthetic)
        # This dedicated invocation takes all connection inputs from its one file.
        for name in tuple(os.environ):
            if name.startswith('PG'):
                del os.environ[name]
        receipt = execute(options, command)
    except (SetupError, OSError) as error:
        print(json.dumps({'error_id': str(error) if isinstance(error, SetupError) else 'operation_unavailable'}))
        return 1
    print(receipt.model_dump_json())
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
