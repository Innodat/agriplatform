#!/usr/bin/env python3
"""Bounded ENV preparation. No runtime adapter, migration or secret reader."""
import argparse
import base64
from contextlib import ExitStack, contextmanager
import hashlib
import json
import math
import os
from pathlib import Path
import re
import socket
import stat
import sys
import time
import uuid

ROOT = Path(os.path.abspath(__file__)).parents[2]
SCHEMA = 'platform/deployment/schema/development-target-v1.json'
BASELINE = 'platform/docs/architecture/contracts/scaffold-dependency-baseline-2026-10-14.md'
CONTRACT = 'platform/docs/architecture/contracts/scaffold-environment-and-generation.md'
SOURCES = ['platform/deployment/resources.py', 'platform/deployment/tests/qualify_resources.py',
           'platform/deployment/dev.py', 'platform/deployment/networks.py',
           'platform/deployment/daemon_images.py', 'platform/deployment/tests/qualify_daemon_images.py',
           'platform/deployment/startup.py',
           'platform/deployment/create_profile.py',
           'platform/deployment/startup_lifecycle.py',
           'platform/deployment/fixtures/supabase-pg17-lifecycle.md',
           'platform/deployment/fixtures/supabase-pg17-bootstrap.txt',
           'platform/deployment/fixtures/supabase-pg17-profile.md', 'platform/deployment/volumes.py',
           'platform/deployment/tests/qualify_volumes.py', 'platform/deployment/tests/qualify_networks.py', SCHEMA, BASELINE, CONTRACT,
           'platform/deployment/fixtures/kdg-synthetic-v1.json', 'platform/deployment/registry.json']
SOURCES += ['platform/deployment/fixtures/supabase-kong-source/' + name for name in
            ['sources.json', 'Defaults.ts', 'container-lifecycle.ts', 'custom_nginx.template.ts',
             'docker-create-args.ts', 'functions-docker.ts', 'go-jwt.ts', 'kong-local-tls.ts',
             'kong.service.ts', 'kong.yml.ts', 'local-config-values.ts', 'service-catalog.ts',
             'start.gates.ts', 'template-render.ts', 'realtime-env.ts']]
SOURCES += ['platform/deployment/fixtures/supabase-kong-image-api-config.json',
            'platform/deployment/fixtures/supabase-kong-image-api-config.md']
SOURCES += ['platform/deployment/fixtures/supabase-gotrue-source/' + name for name in
            ['sources.json', 'gotrue.service.ts', 'go-duration.ts', 'password-requirements.ts',
             'internal-db-connection.ts', 'selected-input.json', 'public-environment.json',
             'docker-ids.ts', 'slim-images.ts']]
LIMIT = 1024 * 1024


class Refusal(Exception):
    def __init__(self, stage, code):
        self.stage, self.code = stage, code


def refuse(stage, code):
    raise Refusal(stage, code)


# Closed observation vocabulary. No request or resource value is retained.
DOCKER_OPERATIONS = frozenset({'unvalidated', 'daemon_version', 'image_inspect',
    'network_create', 'network_inspect', 'network_remove',
    'volume_create', 'volume_inspect', 'volume_remove', 'volume_use',
    'container_create', 'container_inspect', 'container_archive', 'container_start',
    'container_stop', 'container_remove', 'exec_create', 'exec_inspect', 'exec_start'})
DOCKER_PHASES = frozenset({'validate', 'connect', 'idle_before', 'send', 'receive',
                           'idle_after', 'budget_after'})
DOCKER_ELAPSED_MAX = 2147483647


def _valid_docker_failure(value):
    return (type(value) is dict and len(value) == 4
            and all(type(key) is str for key in value)
            and set(value) == {'schema_version', 'operation', 'phase', 'elapsed_ms'}
            and type(value['schema_version']) is int and value['schema_version'] == 1
            and type(value['operation']) is str and value['operation'] in DOCKER_OPERATIONS
            and type(value['phase']) is str and value['phase'] in DOCKER_PHASES
            and type(value['elapsed_ms']) is int and 0 <= value['elapsed_ms'] <= DOCKER_ELAPSED_MAX)


OWNER_CHECKS = {'acquisition': frozenset({'custody', 'already_expired'}),
                'fresh': frozenset({'custody', 'already_expired'}),
                'guard': frozenset({'budget', 'already_expired'})}


def _valid_owner_failure(value):
    return (type(value) is dict and len(value) == 4
            and all(type(key) is str for key in value)
            and set(value) == {'schema_version', 'scope', 'check', 'elapsed_ms'}
            and type(value['schema_version']) is int and value['schema_version'] == 1
            and type(value['scope']) is str and value['scope'] in OWNER_CHECKS
            and type(value['check']) is str and value['check'] in OWNER_CHECKS[value['scope']]
            and type(value['elapsed_ms']) is int and 0 <= value['elapsed_ms'] <= DOCKER_ELAPSED_MAX)


@contextmanager
def _owner_observation(scope, check, deadline):
    """Observe an existing timeout boundary without changing its checks or error."""
    started = None
    try:
        entry, limit = time.monotonic(), deadline()
        if (type(entry) in (int, float) and math.isfinite(entry)
                and type(limit) in (int, float) and math.isfinite(limit)):
            started = entry
            if entry >= limit:
                check = 'already_expired'
    except Exception:
        pass
    try:
        yield
    except BaseException as error:
        try:
            values = BaseException.__dict__['__dict__'].__get__(error)
            if (started is not None and isinstance(error, Refusal)
                    and dict.get(values, 'stage') == 'docker' and dict.get(values, 'code') == 'docker_timeout'
                    and not _valid_owner_failure(dict.get(values, 'owner_failure'))
                    and not _valid_docker_failure(dict.get(values, 'docker_failure'))):
                ended = time.monotonic()
                if type(ended) in (int, float) and math.isfinite(ended):
                    observation = {'schema_version': 1, 'scope': scope, 'check': check,
                        'elapsed_ms': int(min(max(0, ended - started) * 1000, DOCKER_ELAPSED_MAX))}
                    if _valid_owner_failure(observation):
                        values['owner_failure'] = observation
        except BaseException:
            # Clock, metadata and attribute failures cannot replace the outcome.
            pass
        raise


def refusal_result(error):
    """Retain the oldest safe observation across bounded cleanup exception chains."""
    result = {'ok': False, 'stage': error.stage, 'code': error.code, 'runtime_ready': False}
    pending, seen, selected, owner_selected = [error], set(), None, None
    # Walk parents before children: deeper/original failures replace wrappers.
    # Both implicit cleanup context and explicit causes count; never stringify.
    for _ in range(32):
        if not pending:
            break
        current = pending.pop()
        if not isinstance(current, BaseException) or id(current) in seen:
            continue
        seen.add(id(current))
        values = BaseException.__dict__['__dict__'].__get__(current)
        diagnostic = dict.get(values, 'docker_failure')
        if _valid_docker_failure(diagnostic):
            selected = diagnostic.copy()
        owner_diagnostic = dict.get(values, 'owner_failure')
        if _valid_owner_failure(owner_diagnostic):
            owner_selected = owner_diagnostic.copy()
        for name in ('__cause__', '__context__'):
            parent = BaseException.__dict__[name].__get__(current)
            if parent is not None:
                pending.append(parent)
    # A truncated ancestry cannot establish which observation was first.
    if selected is not None and not pending:
        result['docker_failure'] = selected
    if owner_selected is not None and not pending:
        result['owner_failure'] = owner_selected
    return result


def _docker_operation(method, path):
    """Categorize only after _docker_request has accepted the complete request."""
    if path == '/version':
        return 'daemon_version'
    if path.startswith('/v1.48/images/'):
        return 'image_inspect'
    if _docker_volume_use_route(path):
        return 'volume_use'
    owner = path.split('/')[2]
    if owner == 'exec':
        return 'exec_start' if method == 'POST' else 'exec_inspect'
    kind = {'networks': 'network', 'volumes': 'volume', 'containers': 'container'}[owner]
    if method == 'DELETE':
        action = 'remove'
    elif method == 'GET':
        action = 'inspect'
    elif method == 'PUT':
        action = 'archive'
    else:
        action = path.rsplit('/', 1)[1].split('?')[0]
        if action == 'exec':
            return 'exec_create'
    return kind + '_' + action


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            refuse('input', 'duplicate_key')
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=pairs,
                      parse_constant=lambda _: refuse('input', 'invalid_json'))


@contextmanager
def directory(path, create=False):
    """Walk from / using pinned directory descriptors; never follow a symlink."""
    path = Path(path)
    if not path.is_absolute() or '..' in path.parts:
        refuse('paths', 'unsafe_path')
    fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY)
    try:
        for component in path.parts[1:]:
            if create:
                try:
                    os.mkdir(component, 0o700, dir_fd=fd)
                except FileExistsError:
                    pass
                else:
                    os.fsync(fd)
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)



@contextmanager
def _snapshot_directories(changed=None):
    """Retain parents for one fresh source observation, then rewalk their paths.

    Files are still opened/read by each caller in its original order. Nothing is
    retained across observations, including descriptors or content. A read or
    cancellation error remains primary if releasing a parent also fails.
    """
    parents = {}
    stack = ExitStack()
    def parent(path):
        path = Path(path)
        if path not in parents:
            fd = stack.enter_context(directory(path))
            info = os.fstat(fd)
            parents[path] = (fd, (info.st_dev, info.st_ino))
        return parents[path][0]
    try:
        yield parent
        for path, (held, identity) in parents.items():
            with directory(path) as current:
                held_info, current_info = os.fstat(held), os.fstat(current)
                if (identity != (held_info.st_dev, held_info.st_ino)
                        or identity != (current_info.st_dev, current_info.st_ino)):
                    if changed is not None:
                        changed()
                    refuse('paths', 'unsafe_path')
    except BaseException:
        try:
            stack.close()
        except BaseException:
            pass
        raise
    else:
        stack.close()

def read_at(fd, name, protected=False):
    file_fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    with os.fdopen(file_fd, 'rb') as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            refuse('paths', 'unsafe_file')
        if protected and (info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600):
            refuse('inventory', 'unprotected_inventory')
        raw = source.read(LIMIT + 1)
        if len(raw) > LIMIT:
            refuse('input', 'input_too_large')
        return raw


def read(path):
    path = Path(path)
    with directory(path.parent) as fd:
        return read_at(fd, path.name)


def validate(value, schema):
    """Evaluate the checked-in schema's deliberately small JSON Schema vocabulary.

    Unsupported assertions fail closed, so editing the schema cannot silently weaken
    runtime validation. No remote schema resolution or third-party bootstrap tools.
    """
    if type(schema) is not dict:
        refuse('schema', 'unsupported_schema')
    supported = {'$schema', '$id', 'title', 'type', 'const', 'enum', 'pattern',
                 'minLength', 'maxLength', 'required', 'properties', 'additionalProperties'}
    if set(schema) - supported:
        refuse('schema', 'unsupported_schema')
    kind = schema.get('type')
    if kind and not {'object': type(value) is dict, 'string': type(value) is str,
                     'integer': type(value) is int}.get(kind, False):
        refuse('input', 'schema_mismatch')
    # Python's True == 1 is deliberately excluded, including nested const arrays.
    if 'const' in schema and json.dumps(value, sort_keys=True) != json.dumps(schema['const'], sort_keys=True):
        refuse('input', 'schema_mismatch')
    if 'enum' in schema and value not in schema['enum']:
        refuse('input', 'schema_mismatch')
    if kind == 'object':
        properties = schema['properties']
        if set(schema['required']) - set(value) or (schema.get('additionalProperties') is False and set(value) - set(properties)):
            refuse('input', 'schema_mismatch')
        for key, item in value.items():
            validate(item, properties[key])
    if kind == 'string':
        if not schema.get('minLength', 0) <= len(value) <= schema.get('maxLength', 512):
            refuse('input', 'schema_mismatch')
        if 'pattern' in schema and re.fullmatch(schema['pattern'], value) is None:
            refuse('input', 'schema_mismatch')


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def source_evidence():
    with _snapshot_directories() as parent:
        return {name: digest(read_at(parent((ROOT / name).parent), (ROOT / name).name))
                for name in SOURCES}


@contextmanager
def free_ports(ports):
    # Hold all probes until preparation finishes. This is a point-in-time check,
    # never an allocation or readiness promise; future up must recheck.
    # Native/compose publication is IPv4 loopback; other interfaces do not reserve it.
    with ExitStack() as stack:
        for port in ports.values():
            try:
                probe = stack.enter_context(socket.socket(socket.AF_INET, socket.SOCK_STREAM))
                probe.bind(('127.0.0.1', port))
            except OSError:
                refuse('ports', 'port_unavailable')
        yield


def check_private(fd):
    info = os.fstat(fd)
    if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o700:
        refuse('inventory', 'unprotected_directory')


def project_identity(target, run_id):
    # Preserve every UUID bit while fitting the selected CLI's project-name limit.
    token = base64.urlsafe_b64encode(uuid.UUID(run_id).bytes).decode().rstrip('=')
    return target['project_id_prefix'] + '-' + token


def configuration(target, run_id):
    """Fixed ENV config for the selected CLI; not application generation."""
    project = json.dumps(project_identity(target, run_id))
    site = json.dumps(target['origins'][0])
    auth_url = json.dumps(target['origins'][1] + '/auth/v1')
    redirect = json.dumps([target['callback_urls'][1]])
    ports = target['ports']
    # Registration/mail qualification belongs only to the closed disposable
    # Scribeswell target. Preserve historical KDG/Leave config bytes exactly.
    scribeswell = target['target_id'] == 'scribeswell-local'
    signup = 'true' if scribeswell else 'false'
    email_provider = 'true' if scribeswell or target['target_id'] == 'leave-local' else 'false'
    confirmation = '\nenable_confirmations = true\notp_expiry = 120' if scribeswell else ''
    return f'''# Generated by platform/deployment/dev.py; do not edit.
# Supabase CLI 2.120.0 configuration only; runtime is unqualified.
project_id = {project}

[api]
enabled = true
port = {ports['supabase_api']}
schemas = []
extra_search_path = []
auto_expose_new_tables = false

[api.tls]
enabled = false

[db]
port = {ports['database']}
shadow_port = {ports['shadow']}
major_version = 17

[db.pooler]
enabled = false

[db.migrations]
enabled = false
schema_paths = []

[db.seed]
enabled = false
sql_paths = []

[realtime]
enabled = false

[studio]
enabled = false
port = {ports['studio']}

[local_smtp]
enabled = {signup}
port = {ports['mail']}

[storage]
enabled = false

[storage.s3_protocol]
enabled = false

[storage.analytics]
enabled = false

[storage.vector]
enabled = false

[auth]
enabled = true
site_url = {site}
external_url = {auth_url}
additional_redirect_urls = {redirect}
enable_signup = {signup}
enable_anonymous_sign_ins = false
enable_manual_linking = false
enable_refresh_token_rotation = true

[auth.email]
enable_signup = {email_provider}{confirmation}

[auth.sms]
enable_signup = false

[edge_runtime]
enabled = false

[analytics]
enabled = false
'''.encode()


def install_configuration(run, target, run_id):
    os.mkdir('supabase', 0o700, dir_fd=run)
    config_dir = os.open('supabase', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=run)
    try:
        fd = os.open('config.toml', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=config_dir)
        with os.fdopen(fd, 'wb') as output:
            output.write(configuration(target, run_id))
            output.flush()
            os.fsync(output.fileno())
        os.fsync(config_dir)
        os.fsync(run)
    finally:
        os.close(config_dir)


def check_configuration(run, target, run_id):
    config_dir = os.open('supabase', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=run)
    try:
        check_private(config_dir)
        directory_info = os.fstat(config_dir)
        if set(os.listdir(config_dir)) != {'config.toml'}:
            refuse('configuration', 'unexpected_config_contents')
        def signature(info):
            return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_nlink,
                    info.st_size, info.st_mtime_ns, info.st_ctime_ns)
        file_info = os.stat('config.toml', dir_fd=config_dir, follow_symlinks=False)
        if read_at(config_dir, 'config.toml', protected=True) != configuration(target, run_id):
            refuse('configuration', 'prepared_config_changed')
        current_directory = os.stat('supabase', dir_fd=run, follow_symlinks=False)
        if ((directory_info.st_dev, directory_info.st_ino, directory_info.st_mode, directory_info.st_uid)
                != (current_directory.st_dev, current_directory.st_ino, current_directory.st_mode, current_directory.st_uid)
                or signature(file_info) != signature(os.stat('config.toml', dir_fd=config_dir, follow_symlinks=False))
                or set(os.listdir(config_dir)) != {'config.toml'}):
            refuse('configuration', 'prepared_config_changed')
    finally:
        os.close(config_dir)


def expected_inventory(target, raw, run_id, sources):
    project = project_identity(target, run_id)
    return {
        'schema_version': 1, 'stage': 'prepared', 'runtime_ready': False,
        'identities_state': 'reserved_only',
        'run_id': run_id, 'target_id': target['target_id'],
        'environment_kind': target['environment_kind'], 'owner_ids': target['owner_ids'],
        'target_sha256': digest(raw), 'source_sha256': sources,
        'fixture_sha256': sources[target['fixture_ref']],
        'registry_sha256': sources[target['release_registry_ref']],
        'schema_sha256': sources[SCHEMA], 'baseline_sha256': sources[BASELINE],
        'configuration_sha256': {'supabase/config.toml': digest(configuration(target, run_id))},
        'identities': {'project': project, 'network': project + '-network',
                       'volumes': {'database': 'supabase_db_' + project},
                       'containers': {owner: project + '-' + owner for owner in target['owner_ids']}},
    }


def prepare(target, raw, run_id, target_path, sources):
    expected = expected_inventory(target, raw, run_id, sources)
    base = ROOT / 'platform/deployment/.local/kdg'
    with free_ports(target['ports']):
        # Validate all preexisting ancestors before mkdir can write anything.
        ancestor = ROOT / 'platform/deployment'
        for component in ['.local', 'kdg', run_id]:
            ancestor = ancestor / component
            if ancestor.exists() or ancestor.is_symlink():
                with directory(ancestor) as ancestor_fd:
                    info = os.fstat(ancestor_fd)
                    if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o022:
                        refuse('inventory', 'unprotected_directory')
        with directory(base, create=True) as parent:
            check_private(parent)
            fresh = False
            try:
                os.mkdir(run_id, 0o700, dir_fd=parent)
                os.fsync(parent)
                fresh = True
            except FileExistsError:
                pass
            run = os.open(run_id, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            try:
                check_private(run)
                if not fresh and set(os.listdir(run)) != {'inventory.json', 'supabase'}:
                    refuse('inventory', 'unexpected_run_contents')
                lock = os.open('.prepare.lock', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=run)
                os.close(lock)
                try:
                    # Recheck source and target observations immediately before installation.
                    if source_evidence() != sources or read(target_path) != raw:
                        refuse('inventory', 'source_changed')
                    if not fresh:
                        check_configuration(run, target, run_id)
                        actual = decode(read_at(run, 'inventory.json', protected=True))
                        if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
                            refuse('inventory', 'prepared_input_changed')
                    else:
                        install_configuration(run, target, run_id)
                        check_configuration(run, target, run_id)
                        temporary = '.inventory-' + uuid.uuid4().hex
                        file_fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=run)
                        # On interruption, incomplete evidence remains; never guess recovery.
                        with os.fdopen(file_fd, 'w') as output:
                            output.write(json.dumps(expected, indent=2, sort_keys=True) + '\n')
                            output.flush()
                            os.fsync(output.fileno())
                        check_configuration(run, target, run_id)
                        if source_evidence() != sources or read(target_path) != raw:
                            refuse('inventory', 'source_changed')
                        # Atomic no-clobber installation; never replace an existing file.
                        os.link(temporary, 'inventory.json', src_dir_fd=run, dst_dir_fd=run, follow_symlinks=False)
                        os.unlink(temporary, dir_fd=run)
                        os.fsync(run)
                finally:
                    os.unlink('.prepare.lock', dir_fd=run)
                    os.fsync(run)
            finally:
                os.close(run)
    return {'ok': True, 'stage': 'prepared', 'code': 'prepared', 'run_id': run_id, 'runtime_ready': False}


def validate_prepared(target, raw, run_id, target_path, sources):
    """Read-only validation: never create, lock, repair or adopt a preparation."""
    run_path = ROOT / 'platform/deployment/.local/kdg' / run_id
    try:
        for ancestor in [run_path.parent.parent, run_path.parent]:
            with directory(ancestor) as parent:
                info = os.fstat(parent)
                if info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) & 0o022:
                    refuse('preparation', 'unprotected_directory')
        with directory(run_path) as run:
            check_private(run)
            if set(os.listdir(run)) != {'inventory.json', 'supabase'}:
                refuse('preparation', 'unexpected_run_contents')
            check_configuration(run, target, run_id)
            actual = decode(read_at(run, 'inventory.json', protected=True))
    except FileNotFoundError:
        refuse('preparation', 'prepared_run_required')
    expected = expected_inventory(target, raw, run_id, sources)
    if json.dumps(actual, sort_keys=True) != json.dumps(expected, sort_keys=True):
        refuse('preparation', 'prepared_input_changed')
    if source_evidence() != sources or read(target_path) != raw:
        refuse('preparation', 'source_changed')


def _docker_volume_use_route(path):
    # One canonical route only: all containers, one exact ENV run-volume filter.
    return re.fullmatch(r'/v1\.48/containers/json\?all=true&filters=%7B%22volume%22%3A%5B%22supabase_db_agriplatform-kdg-[A-Za-z0-9_-]{22}%22%5D%7D', path) is not None


def _docker_disposable_create(body):
    if type(body) is not dict or type(body.get('HostConfig')) is not dict:
        return False
    expected = {'Memory': 2147483648, 'MemorySwap': 2147483648, 'NanoCpus': 2000000000,
                'PidsLimit': 256, 'Privileged': False,
                'RestartPolicy': {'Name': 'no', 'MaximumRetryCount': 0},
                'LogConfig': {'Type': 'none', 'Config': {}}}
    host = body['HostConfig']
    return all(type(host.get(k)) is type(v) and host[k] == v for k, v in expected.items())


def _docker_auth_create(path, body):
    import create_profile
    match = re.fullmatch(r'/v1\.48/containers/create\?name=supabase_auth_migrate_(agriplatform-kdg-[A-Za-z0-9_-]{22})&platform=linux%2Famd64', path)
    if not match or type(body) is not dict:
        return False
    project = match[1]
    host = body.get('HostConfig')
    if type(host) is not dict or type(host.get('NetworkMode')) is not str or not re.fullmatch('[0-9a-f]{64}', host['NetworkMode']):
        return False
    network = host['NetworkMode']
    expected_host = {'AutoRemove': False, 'NetworkMode': network, 'CgroupnsMode': 'private',
                     'ExtraHosts': ['host.docker.internal:host-gateway'],
                     'RestartPolicy': {'Name': 'no', 'MaximumRetryCount': 0},
                     'Memory': 2147483648, 'MemorySwap': 2147483648,
                     'NanoCpus': 2000000000, 'PidsLimit': 256,
                     'LogConfig': {'Type': 'none', 'Config': {}}, 'Privileged': False}
    env = body.get('Env')
    return (set(body) == {'Image', 'Env', 'Cmd', 'Labels', 'HostConfig', 'NetworkingConfig'}
            and type(body.get('Image')) is str and re.fullmatch(r'public\.ecr\.aws/supabase/gotrue@sha256:[0-9a-f]{64}', body['Image']) is not None
            and create_profile._exact_tree(host, expected_host)
            and create_profile._exact_tree(body.get('Cmd'), ['gotrue', 'migrate'])
            and create_profile._exact_tree(body.get('Labels'), {'com.supabase.cli.project': project, 'com.docker.compose.project': project})
            and create_profile._exact_tree(body.get('NetworkingConfig'), {'EndpointsConfig': {network: {}}})
            and type(env) is list and len(env) == 6 and all(type(v) is str for v in env)
            and env[0] == 'API_EXTERNAL_URL=http://localhost:55481/auth/v1'
            and env[1:3] == ['GOTRUE_LOG_LEVEL=error', 'GOTRUE_DB_DRIVER=postgres']
            and env[3] == 'GOTRUE_DB_DATABASE_URL=postgresql://supabase_auth_admin:postgres@supabase_db_' + project + ':5432/postgres'
            and env[4:] == ['GOTRUE_SITE_URL=http://localhost:5188', 'GOTRUE_JWT_SECRET=super-secret-jwt-token-with-at-least-32-characters-long'])


def _docker_persistence_route(method, path, body):
    import startup_lifecycle
    return ((method == 'POST' and re.fullmatch(r'/v1\.48/containers/[0-9a-f]{64}/exec', path)
             and (startup_lifecycle.valid_persistence_exec(body) or startup_lifecycle.valid_auth_catalog_exec(body) or startup_lifecycle.valid_cli_db_backend_exec(body) or startup_lifecycle.valid_api_default_privileges_bounded_exec(body)))
            or (method == 'POST' and re.fullmatch(r'/v1\.48/exec/[0-9a-f]{64}/start', path)
                and type(body) is dict and set(body) == {'Detach', 'Tty'}
                and body['Detach'] is True and body['Tty'] is False)
            or (method == 'GET' and re.fullmatch(r'/v1\.48/exec/[0-9a-f]{64}/json', path) and body is None))


def _docker_request(method, path, body, persistent, *, _kong_fixture=None):
    kong_scoped = False
    if _kong_fixture is not None:
        # A per-exchange operand, never retained as ambient session authority.
        import create_profile
        try:
            expected = create_profile._kong_disposable_request(_kong_fixture)
            kong_scoped = (persistent is True and (
                (method == 'POST' and path == expected['path']
                 and create_profile._exact_tree(body, expected['body']))
                or (method == 'GET' and body is None and path ==
                    '/v1.48/containers/supabase_kong_disposable_' + _kong_fixture['project'] + '/json')))
        except (Refusal, KeyError, TypeError, AttributeError, ValueError):
            refuse('docker', 'docker_request_invalid')
        if not kong_scoped:
            refuse('docker', 'docker_request_invalid')
    if not (kong_scoped or (method == 'GET' and body is None and (path == '/version'
            or _docker_volume_use_route(path)
            or persistent and re.fullmatch(r'/v1\.48/containers/[0-9a-f]{64}/json', path)
            or persistent and re.fullmatch(r'/v1\.48/containers/supabase_(?:db|auth_migrate)_agriplatform-kdg-[A-Za-z0-9_-]{22}/json', path)
            or re.fullmatch(r'/v1\.48/(?:networks|volumes)/[A-Za-z0-9_-]{1,128}', path)
            or re.fullmatch(r'/v1\.48/images/(?:public\.ecr\.aws/supabase/(?:postgres|gotrue|postgrest|kong)@)?sha256:[0-9a-f]{64}/json', path)))
            or (method == 'POST' and path in ['/v1.48/networks/create', '/v1.48/volumes/create'] and type(body) is dict)):
        if not persistent or not (_docker_persistence_route(method, path, body) or (method == 'POST' and _docker_auth_create(path, body)) or (method == 'POST' and _docker_disposable_create(body) and re.fullmatch(r'/v1\.48/containers/create\?name=supabase_db_agriplatform-kdg-[A-Za-z0-9_-]{22}&platform=linux%2Famd64', path))
                or (method == 'PUT' and type(body) is bytes and re.fullmatch(r'/v1\.48/containers/[0-9a-f]{64}/archive\?path=%2F', path))
                or (method == 'POST' and body is None and re.fullmatch(r'/v1\.48/containers/[0-9a-f]{64}/(?:start|stop\?t=5)', path))
                or (method == 'DELETE' and body is None and (re.fullmatch(r'/v1\.48/containers/[0-9a-f]{64}\?force=(?:true|false)', path)
                    or re.fullmatch(r'/v1\.48/(?:networks/[0-9a-f]{64}|volumes/supabase_db_agriplatform-kdg-[A-Za-z0-9_-]{22})', path)))):
            refuse('docker', 'docker_request_invalid')
    # Exact bytes are admitted only by the persistent canonical archive route.
    # Bound them before constructing or copying the combined request.
    binary = type(body) is bytes
    if binary and len(body) > 65536:
        refuse('docker', 'docker_request_invalid')
    payload = b'' if body is None else body if binary else json.dumps(body, sort_keys=True, separators=(',', ':')).encode()
    request = (method + ' ' + path + ' HTTP/1.1\r\nHost: localhost\r\nConnection: ' + ('keep-alive' if persistent else 'close') + '\r\n').encode()
    if body is not None:
        request += (b'Content-Type: application/x-tar\r\n' if type(body) is bytes else b'Content-Type: application/json\r\n') + b'Content-Length: ' + str(len(payload)).encode() + b'\r\n'
    request += b'\r\n'
    if (binary and len(request) > 1024) or (not binary and len(request) + len(payload) > 16384):
        refuse('docker', 'docker_request_invalid')
    return request + payload


def _docker_response(stream, budget, deadline, persistent, path):
    def invalid():
        refuse('docker', 'docker_response_invalid')

    def chunked(raw, header_size):
        payload, consumed, chunks = bytearray(), 0, 0
        def more():
            nonlocal raw
            budget()
            piece = stream.recv(4096)
            if time.monotonic() >= deadline:
                refuse('docker', 'docker_timeout')
            if not piece or header_size + consumed + len(raw) + len(piece) > 65536:
                invalid()
            raw += piece
        while True:
            while b'\r\n' not in raw:
                if len(raw) > 5:
                    invalid()
                more()
            line, raw = raw.split(b'\r\n', 1)
            if not re.fullmatch(rb'[0-9a-fA-F]{1,5}', line):
                invalid()
            size = int(line, 16)
            chunks += 1
            consumed += len(line) + 2
            if chunks > 4096 or size > 65536 - header_size - consumed:
                invalid()
            while len(raw) < size + 2:
                more()
            if raw[size:size+2] != b'\r\n':
                invalid()
            payload.extend(raw[:size])
            raw = raw[size+2:]
            consumed += size + 2
            if size == 0:
                if raw:
                    invalid()
                return bytes(payload)

    data = b''
    length = body_start = None
    while True:
        budget()
        chunk = stream.recv(4096)
        if time.monotonic() >= deadline:
            refuse('docker', 'docker_timeout')
        if not chunk:
            invalid()
        data += chunk
        if len(data) > 65536:
            invalid()
        if body_start is None and b'\r\n\r\n' in data:
            header, _ = data.split(b'\r\n\r\n', 1)
            lines = header.split(b'\r\n')
            if not re.fullmatch(rb'HTTP/1\.[01] [1-5][0-9]{2} [\x20-\x7e]*', lines[0]):
                invalid()
            status = int(lines[0].split(b' ')[1])
            fields = {}
            for line in lines[1:]:
                if b':' not in line:
                    invalid()
                name, value = line.split(b':', 1)
                name = name.lower()
                if (name in fields or not re.fullmatch(rb'[a-z0-9-]+', name)
                        or any(byte < 32 and byte != 9 or byte == 127 for byte in value)):
                    invalid()
                fields[name] = value.strip()
            is_chunked = b'transfer-encoding' in fields
            if is_chunked and (fields[b'transfer-encoding'] != b'chunked' or b'content-length' in fields or status == 204):
                invalid()
            if status == 204 and b'content-length' not in fields:
                fields[b'content-length'] = b'0'
            if (b'content-encoding' in fields
                    or not is_chunked and not re.fullmatch(rb'[0-9]{1,5}', fields.get(b'content-length', b''))):
                invalid()
            if persistent and (not lines[0].startswith(b'HTTP/1.1 ')
                    or b'close' in [token.strip().lower() for token in fields.get(b'connection', b'').split(b',')]):
                invalid()
            if is_chunked:
                body_start = len(header) + 4
                payload = chunked(data[body_start:], body_start)
                data, length = data[:body_start] + payload, len(payload)
                break
            length, body_start = int(fields[b'content-length']), len(header) + 4
            if not 0 <= length <= 65536 - body_start:
                invalid()
        if body_start is not None and len(data) >= body_start + length:
            if len(data) != body_start + length:
                invalid()
            break
    if status in (200, 204) and length == 0 and re.fullmatch(r'/v1\.48/(?:exec/[0-9a-f]{64}/start|containers/[0-9a-f]{64}/(?:archive\?path=%2F|start|stop\?t=5)|containers/[0-9a-f]{64}\?force=(?:true|false)|networks/[0-9a-f]{64}|volumes/supabase_db_agriplatform-kdg-[A-Za-z0-9_-]{22})', path):
        return status, None
    if status == 204:
        invalid()
    if status not in (200, 201):
        return status, None
    try:
        response = decode(data[body_start:])
    except (Refusal, ValueError, UnicodeError, RecursionError):
        invalid()
    if type(response) is not (list if _docker_volume_use_route(path) else dict):
        invalid()
    return status, response


class DockerSession:
    """One bounded Unix connection. Failure permanently invalidates it; never replay.

    Connect lazily after validating the first fixed-route request. The caller owns
    preparation checks and the operation deadline. A session belongs to one
    sequential caller; concurrent use and pipelining are unsupported.
    """
    def __init__(self, *, _socket_path='/var/run/docker.sock', deadline=None, _persistent=True):
        self.endpoint = _socket_path
        self.deadline = time.monotonic() + 5 if deadline is None else deadline
        self.persistent = _persistent
        self.stream = None
        self.closed = False
        self.docker_failure = None

    def __enter__(self):
        if self.closed:
            error = Refusal('docker', 'docker_session_closed')
            if self.docker_failure is not None:
                error.docker_failure = self.docker_failure.copy()
            raise error
        return self

    def close(self):
        self.closed = True
        stream, self.stream = self.stream, None
        if stream is not None:
            stream.close()

    def __exit__(self, *args):
        try:
            self.close()
        except OSError:
            if not args or args[0] is None:
                raise

    def budget(self):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            refuse('docker', 'docker_timeout')
        self.stream.settimeout(remaining)

    def idle(self):
        # Bytes pending before a request are unsolicited, including late trailing
        # response bytes. EOF also makes the session permanently unusable.
        import select
        poller = select.poll()
        poller.register(self.stream, select.POLLIN)
        if poller.poll(0):
            refuse('docker', 'docker_response_invalid')

    def exchange(self, method, path, body=None, *, _kong_fixture=None):
        started = None
        operation, phase = 'unvalidated', 'validate'
        try:
            if self.closed:
                refuse('docker', 'docker_session_closed')
            started = time.monotonic()
            request = _docker_request(method, path, body, self.persistent, **({'_kong_fixture': _kong_fixture} if _kong_fixture is not None else {}))
            operation = _docker_operation(method, path)
            if self.stream is None:
                phase = 'connect'
                self.stream = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
                self.budget()
                self.stream.connect(self.endpoint)
            elif self.persistent:
                phase = 'idle_before'
                self.idle()
            phase = 'send'
            self.budget()
            self.stream.sendall(request)
            phase = 'receive'
            result = _docker_response(self.stream, self.budget, self.deadline, self.persistent, path)
            if self.persistent:
                phase = 'idle_after'
                self.idle()
            phase = 'budget_after'
            self.budget()
            return result
        except BaseException as error:
            try:
                if self.docker_failure is None and started is not None:
                    elapsed = max(0, time.monotonic() - started)
                    self.docker_failure = {'schema_version': 1, 'operation': operation,
                        'phase': phase, 'elapsed_ms': int(min(elapsed * 1000, DOCKER_ELAPSED_MAX))}
                if _valid_docker_failure(self.docker_failure):
                    BaseException.__dict__['__dict__'].__get__(error)['docker_failure'] = self.docker_failure.copy()
            except BaseException:
                # Optional observation must never replace the transport failure.
                pass
            finally:
                try:
                    self.close()
                except OSError:
                    # The active exchange failure remains authoritative.
                    pass
            if isinstance(error, (TimeoutError, OSError)):
                refusal = Refusal('docker', 'docker_timeout' if isinstance(error, TimeoutError) else 'docker_unavailable')
                if _valid_docker_failure(self.docker_failure):
                    refusal.docker_failure = self.docker_failure.copy()
                raise refusal from error
            raise


def docker_exchange(method, path, body=None, *, _socket_path='/var/run/docker.sock', deadline=None):
    """Compatible single exchange, using the same route and framing checks."""
    with DockerSession(_socket_path=_socket_path, deadline=deadline, _persistent=False) as session:
        return session.exchange(method, path, body)


def docker_prerequisite(*, _socket_path='/var/run/docker.sock', deadline=None, _session=None):
    """Inspect one fixed local daemon. No CLI/context, redirects or write API."""
    status, response = (docker_exchange('GET', '/version', _socket_path=_socket_path, deadline=deadline)
                        if _session is None else _session.exchange('GET', '/version'))
    if status != 200 or response.get('Os') != 'linux':
        refuse('docker', 'docker_response_invalid')
    version = response.get('Version')
    if type(version) is not str or not re.fullmatch(r'(0|[1-9][0-9]{0,3})\.(0|[1-9][0-9]{0,3})\.(0|[1-9][0-9]{0,3})', version):
        refuse('docker', 'docker_response_invalid')
    if tuple(map(int, version.split('.'))) < (28, 0, 0):
        refuse('docker', 'docker_28_required')
    return version

class Parser(argparse.ArgumentParser):
    def error(self, message):
        refuse('arguments', 'invalid_arguments')


def main(argv=None):
    arguments = sys.argv[1:] if argv is None else list(argv)
    if any(item == '--supabase' or item.startswith('--supabase=') for item in arguments):
        import native_cli
        return native_cli.main(arguments)
    try:
        parser = Parser(add_help=False, allow_abbrev=False)
        parser.add_argument('command', choices=['prepare', 'up', 'verify', 'stop', 'reset'])
        parser.add_argument('--target', required=True)
        parser.add_argument('--run-id', required=True)
        parser.add_argument('--confirm-target')
        args = parser.parse_args(argv)
        if str(uuid.UUID(args.run_id)) != args.run_id:
            refuse('arguments', 'invalid_run_id')
        target_path = Path(args.target)
        if '..' in target_path.parts:
            refuse('paths', 'unsafe_path')
        target_path = Path(os.path.abspath(target_path))
        raw = read(target_path)
        target = decode(raw)
        validate(target, decode(read(ROOT / SCHEMA)))
        if target['workspace_root'] != str(ROOT):
            refuse('paths', 'workspace_mismatch')
        if args.command == 'reset' and args.confirm_target != target['target_id']:
            refuse('confirmation', 'target_confirmation_required')
        if args.command != 'reset' and args.confirm_target is not None:
            refuse('arguments', 'invalid_arguments')
        sources = source_evidence()
        if args.command == 'up':
            validate_prepared(target, raw, args.run_id, target_path, sources)
            with free_ports(target['ports']):
                docker_prerequisite()
                refuse('up', 'runtime_adapter_unqualified')
        if args.command != 'prepare':
            refuse(args.command, 'runtime_adapter_unqualified')
        result = prepare(target, raw, args.run_id, target_path, sources)
        status = 0
    except Refusal as error:
        result = refusal_result(error)
        status = 2
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        # Never expose raw configuration, OS errors, JSON excerpts or exception messages.
        result = {'ok': False, 'stage': 'validation', 'code': 'unsafe_or_unavailable_input', 'runtime_ready': False}
        status = 2
    print(json.dumps(result, sort_keys=True))
    return status


if __name__ == '__main__':
    sys.exit(main())
