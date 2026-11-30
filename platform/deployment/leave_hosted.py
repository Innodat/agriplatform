"""Build-time Leave qualification against the completed hosted owner release.

This adapter has no target connection or execution operation. Hosted ledger names
stay distinct from canonical histories. Preparation extends retained deployment
bytes; the ordinary registry coordinator cannot safely reconstruct that deployment.
"""
from copy import deepcopy
from hashlib import sha256
import importlib.util
from importlib.machinery import all_suffixes
import json
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit, unquote

ROOT = Path(__file__).resolve().parents[2]
FROZEN = ROOT/'apps/scribeswell/.local/shared-adoption-identity30'
PROFILE = 'hosted-e1-v1'
IDENTITY = 'identity_0031_e1_hosted'
ACCESS = 'access_0020_hosted'
REFERENCE = '7420343a374758599dacf4b8d93dc690197bb8bc0bec2fbee4441b145b617b85'
SOURCE_BINDING = '0d8befdb480bc438116dc89e4f922a0ffd171ff3d34dd45cf850a159314e9fae'
SOURCE_REVISION = '59e2c8884cad24bb2f6e99fc519b2e6dc5bc9d84'
COMPLETION = 'apps/scribeswell/docs/evidence/production-studies-completion-20261104.json'
COMPLETION_SHA256 = '6d7981abe88c1c35806021f3440784a35e6cc23bfb87a0655616fd3ca864d5f0'
PTS_SUCCESSOR = 'apps/pts/docs/evidence/reader-cache-publication-20261105.json'
PTS_SUCCESSOR_SHA256 = '41cd52ab016a33fd060c8f1d56831aa99615b2530c0bcd97928b44dd6b73f897'
SERVICES = {'access', 'content', 'directory', 'pts', 'scribeswell', 'gateway'}
CHECKS = {'hosted-history-and-reference', 'leave-admission-selection-audit',
          'current-session-and-preferences', 'dedicated-key-and-cross-scope-denial',
          'leave-migration-failure-repeat-recovery'}
NATIVE_IMAGE = 'sha256:81c6dd7dfc77117c0932097c0c1aef887991035c963ee9b5cb4d08a51caf566a'
AUTH_IMAGE = 'sha256:1181bff5ba4ce440013a63cef9f4cf13024c432d705c9b1fbc9e5b949e852f48'
PACKAGES = {'fastapi': '0.143.0', 'pydantic': '2.14.1', 'SQLAlchemy': '2.1.4',
            'psycopg': '3.3.6', 'alembic': '1.20.0', 'httpx': '0.28.1', 'rfc8785': '0.1.4'}
OBSERVATIONS = {
    'hosted-history-and-reference': {'identity': [IDENTITY], 'access': [ACCESS], 'owner_verify': 'head'},
    'leave-admission-selection-audit': {'admission_status': 200, 'selection_status': 200, 'audit_rows': 1, 'event_type': 'leave.organization_context_selected'},
    'current-session-and-preferences': {'session_status': 200, 'preference_status': 200, 'preferred_locale': 'pt', 'revoked_session_status': 401},
    'dedicated-key-and-cross-scope-denial': {'wrong_key_status': 403, 'cross_scope_status': 403, 'cross_owner_sqlstate': '42501'},
    'leave-migration-failure-repeat-recovery': {'upgrade_exit': 0, 'repeat_exit': 0, 'failure_exit': 1, 'recovery_exit': 0, 'revision': '0002_selection'},
}


def refuse(code='leave_hosted_input_invalid'):
    raise ValueError(code)


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def binding(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def strict(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result: refuse()
            result[key] = value
        return result
    try:
        if len(raw) > 2*1024*1024: refuse()
        return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: refuse())
    except (TypeError, UnicodeError, json.JSONDecodeError):
        refuse()


def reference(value, *, private=False):
    if (type(value) is not dict or set(value) != {'path', 'sha256'}
            or not isinstance(value['path'], str) or not isinstance(value['sha256'], str)): refuse()
    path = Path(value['path'])
    if (not path.is_absolute() or path != path.resolve() or not path.is_file()
            or path.is_symlink() or not re.fullmatch('[a-f0-9]{64}', value['sha256'])
            or digest(path) != value['sha256']): refuse('leave_hosted_reference_changed')
    if private and path.stat().st_mode & 0o077: refuse('leave_hosted_private_input_required')
    return path


def owner_binding(root=FROZEN):
    """Check all623 frozen pins, including the complete transitive owner closure.

    This stdlib path is safe on the host. Actual native qualification additionally
    invokes the owner's trusted_reference/verify using its qualified interpreter.
    Never recompute this pin document from current root sources to bless drift.
    """
    root = Path(root)
    pins = strict(Path(__file__).with_name('leave-hosted-owner-pins.json').read_bytes())
    if type(pins) is not dict or len(pins) != 623 or binding(pins) != SOURCE_BINDING:
        refuse('leave_hosted_frozen_closure_changed')
    for name, expected in pins.items():
        path = root/name
        if (Path(name).is_absolute() or '..' in Path(name).parts or path.is_symlink()
                or not path.is_file() or digest(path) != expected):
            refuse('leave_hosted_frozen_closure_changed')
    selected = strict((root/'services/access/hosted/e1-operational-reference.json').read_bytes())
    if (digest(root/'services/access/hosted/e1-operational-reference.json') != REFERENCE
            or selected['profile'] != PROFILE or selected['identity_head'] != IDENTITY
            or selected['access_head'] != ACCESS): refuse('leave_hosted_owner_profile_invalid')
    return {'profile': PROFILE, 'identity_revision': IDENTITY, 'access_revision': ACCESS,
            'owner_reference_sha256': REFERENCE, 'source_revision': SOURCE_REVISION,
            'source_binding_sha256': SOURCE_BINDING, 'sources': pins}


def completion(root=FROZEN):
    path = Path(root)/COMPLETION
    if digest(path) != COMPLETION_SHA256: refuse('leave_hosted_completion_changed')
    value = strict(path.read_bytes())
    if (value['source_revision'] != SOURCE_REVISION or value['source_binding_sha256'] != SOURCE_BINDING
            or value['profile'] != PROFILE or value['owner_reference_sha256'] != REFERENCE):
        refuse('leave_hosted_completion_changed')
    return value


def retained_images():
    images = {key: row['execution_reference'] for key, row in completion()['qualified_images'].items() if key in SERVICES}
    path = ROOT/PTS_SUCCESSOR
    if digest(path) != PTS_SUCCESSOR_SHA256: refuse('leave_hosted_pts_successor_changed')
    successor = strict(path.read_bytes())
    images['pts'] = successor['api_image']['published_reference']
    return images


def consumer_sources():
    paths = [Path(__file__), Path(__file__).with_name('prepare-leave-hosted.py'),
             Path(__file__).with_name('host-release.py'), Path(__file__).with_name('release.py'),
             Path(__file__).with_name('target_contract.py'), Path(__file__).with_name('render_gateway.py'),
             ROOT/'apps/leave/deployment/manifest.json',
             ROOT/'platform/builder-cli/scripts/leave_hosted_profile_fixture.py']
    paths += [p for p in (ROOT/'apps/leave/api').rglob('*') if p.is_file()
              and p.suffix in ('.py', '.sql', '.ini', '.json', '.toml', '.lock')
              and not any(part.startswith('.') or part in ('__pycache__', 'runtime-bundle')
                          for part in p.relative_to(ROOT/'apps/leave/api').parts)]
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(set(paths))}


def owner_execution_sources():
    """Same importable-file custody convention as frozen Qualification.save."""
    sources = strict((FROZEN/'services/access/hosted/e1-operational-reference.json').read_bytes())['source_pins']
    return sources | {p.relative_to(FROZEN).as_posix(): digest(p)
                      for p in (FROZEN/'services/access').rglob('*')
                      if p.is_file() and p.name.endswith(tuple(all_suffixes()))}


def verify_stage_evidence(name, refs, target):
    expected_names = {
        'hosted-history-and-reference': {'owner-native', 'container'},
        'leave-admission-selection-audit': {'http-and-audit', 'owner-commands'},
        'current-session-and-preferences': {'http'},
        'dedicated-key-and-cross-scope-denial': {'actual-denials'},
        'leave-migration-failure-repeat-recovery': {'leave-upgrade', 'leave-repeat', 'leave-failure', 'leave-recovery', 'blocked'},
    }
    if type(refs) is not dict or set(refs) != expected_names[name]: refuse('leave_hosted_qualification_incomplete')
    records = {key: strict(reference(item, private=True).read_bytes()) for key, item in refs.items()}
    try:
        if name == 'hosted-history-and-reference':
            native = records['owner-native']; inspected = records['container']
            expected = {'schema_version', 'profile', 'identity_head', 'access_head', 'canonical_migrations_executed', 'activation_allowed', 'reference_sha256', 'source_sha256', 'steps', 'complete'}
            if (type(native) is not dict or set(native) != expected or native['schema_version'] != 1
                    or native['profile'] != PROFILE or native['identity_head'] != IDENTITY or native['access_head'] != ACCESS
                    or native['reference_sha256'] != REFERENCE or native['canonical_migrations_executed'] is not False
                    or native['activation_allowed'] is not False or native['complete'] is not True
                    or native['source_sha256'] != owner_execution_sources()
                    or not native['steps'] or native['steps'][-1]['label'] != 'source-custody-preserved'
                    or any(step.get('status') != 'passed' for step in native['steps'])
                    or inspected['Id'] != target['container_id'] or inspected['Image'] != NATIVE_IMAGE
                    or inspected['NetworkSettings']['Ports']['5432/tcp'] != [{'HostIp': '127.0.0.1', 'HostPort': str(target['port'])}]): refuse()
        elif name == 'leave-migration-failure-repeat-recovery':
            for key in ('leave-upgrade', 'leave-repeat', 'leave-recovery'):
                report = records[key]; owner = report['owners']['leave']
                if (set(report) != {'complete', 'outcome_requires_reconciliation', 'owners'} or report['complete'] is not True
                        or report['outcome_requires_reconciliation'] is not False or set(report['owners']) != {'leave'}
                        or set(owner) != {'before', 'revision', 'status'} or owner['revision'] != '0002_selection'
                        or owner['status'] != 'succeeded' or owner['before'] not in ([], ['0001_baseline'], ['0002_selection'])): refuse()
            if (records['leave-failure']['complete'] is not False or records['leave-failure']['outcome_requires_reconciliation'] is not True
                    or records['leave-failure']['owners']['leave']['status'] != 'failed'
                    or records['blocked']['activated'] is not False or records['blocked']['code'] != 'migration_failed'): refuse()
        elif name == 'leave-admission-selection-audit':
            record = records['http-and-audit']; selection = record['selection']; admitted = record['admission']['organizations']
            if (set(record) != {'selection', 'admission', 'audit'} or selection['status'] != 'committed'
                    or selection['result']['command'] != 'select_organization' or len(admitted) != 1
                    or selection['result']['org_id'] != admitted[0]['org_id']
                    or record['audit'] != [['leave.organization_context_selected', 1, int(admitted[0]['membership_id'])]]
                    or not isinstance(records['owner-commands'], list) or not records['owner-commands']): refuse()
        elif name == 'current-session-and-preferences':
            record = records['http']
            if (set(record['session']) != {'account_id', 'session_id', 'credential_expires_at', 'observed_at'}
                    or record['preferences']['preferred_locale'] != 'pt' or record['revoked_session_status'] != 401
                    or record['provider_image'] != AUTH_IMAGE): refuse()
        elif records['actual-denials'] != OBSERVATIONS[name]: refuse()
    except (KeyError, TypeError, IndexError, AttributeError):
        refuse('leave_hosted_qualification_incomplete')


def qualified_adoption(value):
    fields = {'profile', 'identity_revision', 'access_revision', 'mode',
              'owner_reference_sha256', 'source_binding_sha256', 'qualification'}
    if (type(value) is not dict or set(value) != fields or value['profile'] != PROFILE
            or value['identity_revision'] != IDENTITY or value['access_revision'] != ACCESS
            or value['mode'] != 'already-compatible' or value['owner_reference_sha256'] != REFERENCE
            or value['source_binding_sha256'] != SOURCE_BINDING): refuse('leave_prerequisites_unqualified')
    owner_binding()
    proof_path = reference(value['qualification'], private=True)
    proof = strict(proof_path.read_bytes())
    if (type(proof) is not dict or set(proof) != {'schema_version', 'profile', 'identity_revision',
            'access_revision', 'owner_reference_sha256', 'source_binding_sha256', 'consumer_sources', 'stages'}
            or type(proof['schema_version']) is not int or proof['schema_version'] != 1
            or any(proof.get(key) != value[key] for key in ('profile', 'identity_revision', 'access_revision',
                    'owner_reference_sha256', 'source_binding_sha256'))
            or proof['consumer_sources'] != consumer_sources()
            or type(proof['stages']) is not dict or set(proof['stages']) != CHECKS):
        refuse('leave_hosted_qualification_stale')
    fixture = None; selected_tools = None
    for name, ref in proof['stages'].items():
        stage = strict(reference(ref, private=True).read_bytes())
        if (type(stage) is not dict or set(stage) != {'stage', 'status', 'fixture', 'consumer_sources_sha256', 'observations', 'evidence', 'execution_tools'}
                or stage['stage'] != name or stage['status'] != 'passed'
                or stage['consumer_sources_sha256'] != binding(proof['consumer_sources'])
                or stage['observations'] != OBSERVATIONS[name]):
            refuse('leave_hosted_qualification_incomplete')
        target = stage['fixture']
        if (type(target) is not dict or set(target) != {'run_id', 'container_id', 'native_image_id', 'nonce', 'port'}
                or target['native_image_id'] != NATIVE_IMAGE
                or any(not isinstance(target[key], str) or not re.fullmatch('[a-f0-9]{64}', target[key]) for key in ('container_id', 'nonce'))
                or not isinstance(target['run_id'], str) or not re.fullmatch('leave-hosted-[a-f0-9]{32}', target['run_id'])
                or type(target['port']) is not int or not 1024 < target['port'] < 65536
                or fixture is not None and target != fixture): refuse('leave_hosted_fixture_unbound')
        fixture = target
        tools = strict(reference(stage['execution_tools'], private=True).read_bytes())
        python = (ROOT/'services/access/.venv/bin/python').resolve()
        if (type(tools) is not dict or set(tools) != {'python_executable', 'python_sha256', 'python_version', 'packages', 'provider_inspection'}
                or tools['python_executable'] != str(python) or tools['python_sha256'] != digest(python)
                or tools['python_version'] != '3.15.0' or tools['packages'] != PACKAGES
                or selected_tools is not None and selected_tools != tools): refuse('leave_hosted_tools_unbound')
        selected_tools = tools
        provider = strict(reference(tools['provider_inspection'], private=True).read_bytes())
        if (provider.get('Image') != AUTH_IMAGE or not isinstance(provider.get('Id'), str)
                or not re.fullmatch('[a-f0-9]{64}', provider['Id'])
                or provider.get('NetworkMode') != 'container:'+target['container_id']): refuse('leave_hosted_provider_unbound')
        verify_stage_evidence(name, stage['evidence'], target)
    return proof


def migration_groups(groups):
    selected = [deepcopy(group) for group in groups if group['id'] == 'leave-owned']
    if len(selected) != 1 or selected[0]['owners'] != ['leave']: refuse('leave_hosted_migration_scope_invalid')
    return selected


def frozen_mechanics():
    """Reuse proven pure retained-topology mechanics, with no Studies authority."""
    path = FROZEN/'apps/scribeswell/deployment/studies_rollout.py'
    spec = importlib.util.spec_from_file_location('_leave_frozen_topology', path)
    module = importlib.util.module_from_spec(spec)
    before = sys.path[:]
    local_imports = ('release_profile', 'studies_release_contract', 'target_contract', 'tls', 'tls.renew')
    original_modules = {name: sys.modules.pop(name) for name in local_imports if name in sys.modules}
    try:
        sys.path[:0] = [str(FROZEN/'apps/scribeswell/deployment'), str(FROZEN/'platform/deployment')]
        spec.loader.exec_module(module)
    finally:
        sys.path[:] = before
        for name in local_imports:
            sys.modules.pop(name, None)
        sys.modules.update(original_modules)
    return module


def environment(ref):
    return frozen_mechanics().environment(reference(ref, private=True).read_text())


def save(path, value):
    raw = value if isinstance(value, str) else json.dumps(value, sort_keys=True, indent=2)+'\n'
    fd = os.open(path, os.O_WRONLY|os.O_CREAT|os.O_EXCL, 0o600)
    with os.fdopen(fd, 'w') as stream:
        stream.write(raw); stream.flush(); os.fsync(stream.fileno())


def prepare(value, output):
    """Prepare retained candidate and recovery files; never execute a command."""
    fields = {'schema_version', 'adoption', 'retained', 'leave', 'bindings'}
    if type(value) is not dict or set(value) != fields or type(value['schema_version']) is not int or value['schema_version'] != 1: refuse()
    qualified_adoption(value['adoption'])
    retained, leave, bindings = value['retained'], value['leave'], value['bindings']
    if (type(retained) is not dict or set(retained) != {'compose', 'gateway', 'runtime', 'frontend_identity'}
            or type(leave) is not dict or set(leave) != {'image', 'migration_image', 'runtime', 'migration_env', 'access_runtime_additions'}
            or type(bindings) is not dict or set(bindings) != {'source_revision', 'site', 'provider', 'pilot', 'recovery', 'catalog'}): refuse()
    if type(retained['runtime']) is not dict or set(retained['runtime']) != SERVICES-{'gateway'}: refuse('leave_hosted_inventory_invalid')
    images = retained_images(); compose = strict(reference(retained['compose']).read_bytes())
    raw_gateway = reference(retained['gateway']).read_text()
    gateway = strict(raw_gateway.removesuffix('#END\n'))
    if type(compose) is not dict or set(compose.get('services', {})) != SERVICES: refuse('leave_hosted_inventory_invalid')
    mechanics = frozen_mechanics()
    network = compose.get('networks', {}).get('default', {}).get('name', compose.get('name', '')+'_default')
    mount = mechanics.retained_topology(compose, network)
    if 'environment' in compose['services']['directory']: refuse('leave_hosted_directory_environment_override')
    for name in SERVICES:
        if compose['services'][name].get('image') != images[name]:
            refuse('leave_hosted_retained_image_changed')
    runtime = {name: environment(ref) for name, ref in retained['runtime'].items()}
    if (runtime['scribeswell'].get('SCRIBESWELL_STUDIES_ENABLED') != 'true'
            or runtime['access'].get('STUDIES_ENROLLMENT_ENABLED') != 'false'):
        refuse('leave_hosted_studies_settings_changed')
    frontend = strict(reference(retained['frontend_identity']).read_bytes())
    if frontend.get('publication') != 'scribeswell' or frontend.get('frontend_bases') != {'pts': '/pts/', 'scribeswell': '/'}:
        refuse('leave_hosted_frontend_identity_invalid')
    if not re.fullmatch('[a-f0-9]{40}', frontend.get('sha', '')) or not re.fullmatch('[0-9]+-[0-9]+', frontend.get('release_attempt', '')):
        refuse('leave_hosted_frontend_identity_invalid')
    for name in ('image', 'migration_image'): mechanics.image(leave[name])
    leave_env, migration_env = environment(leave['runtime']), environment(leave['migration_env'])
    project = runtime['access'].get('SUPABASE_URL')
    from target_contract import database_url
    database_url(leave_env.get('LEAVE_DATABASE_URL', ''), project, 'leave_runtime')
    def exact_role_url(url, role, scheme=None, explicit_port=False):
        parsed = urlsplit(url)
        if unquote(parsed.username or '') != role or scheme is not None and parsed.scheme != scheme:
            refuse('leave_hosted_consumer_database_invalid')
        if explicit_port and (parsed.port is None or not 1 <= parsed.port <= 65535):
            refuse('leave_hosted_consumer_database_invalid')
    exact_role_url(leave_env['LEAVE_DATABASE_URL'], 'leave_runtime', 'postgresql+psycopg')
    if set(migration_env) != {'SUPABASE_URL', 'LEAVE_MIGRATION_DATABASE_URL'} or migration_env['SUPABASE_URL'] != project:
        refuse('leave_hosted_migration_scope_invalid')
    database_url(migration_env['LEAVE_MIGRATION_DATABASE_URL'], project, 'leave_migrator')
    exact_role_url(migration_env['LEAVE_MIGRATION_DATABASE_URL'], 'leave_migrator', 'postgresql+psycopg')
    if set(leave_env) != {'LEAVE_DATABASE_URL', 'LEAVE_ACCESS_ORIGIN', 'LEAVE_SERVICE_KEY', 'LEAVE_CURRENT_SESSION_SERVICE_KEY', 'LEAVE_PREFERENCES_SERVICE_KEY'} or leave_env['LEAVE_ACCESS_ORIGIN'] != 'http://access:8000': refuse()
    pairs = {'LEAVE_SERVICE_KEY': 'LEAVE_SERVICE_KEY', 'LEAVE_CURRENT_SESSION_SERVICE_KEY': 'LEAVE_CURRENT_SESSION_SERVICE_KEY', 'LEAVE_PREFERENCES_SERVICE_KEY': 'IDENTITY_PREFERENCES_SERVICE_KEY'}
    access = deepcopy(runtime['access'])
    additions = leave['access_runtime_additions']
    if type(additions) is not dict or set(additions)-{'IDENTITY_PREFERENCES_DATABASE_URL'}: refuse('leave_hosted_runtime_addition_invalid')
    for field, added in additions.items():
        if field in access and access[field] != added: refuse('leave_hosted_retained_runtime_changed')
        access[field] = added
    for key, paired in pairs.items():
        selected = leave_env[key]
        if (not 32 <= len(selected) <= 256 or any(not 33 <= ord(c) <= 126 for c in selected)
                or any(selected == existing for field, existing in access.items() if field.endswith('_SERVICE_KEY') and field != paired)
                or paired in access and access[paired] != selected): refuse('leave_service_pair_invalid')
        access[paired] = selected
    if len({leave_env[key] for key in pairs}) != 3: refuse('leave_service_pair_invalid')
    # Preferences/current-session need the exact restricted owner URLs already
    # provisioned by the selected owner, never a broad Access credential.
    for field, role in {'IDENTITY_PREFERENCES_DATABASE_URL': 'identity_preferences_runtime', 'IDENTITY_CURRENT_SESSION_DATABASE_URL': 'identity_current_session_runtime'}.items():
        database_url(access.get(field, ''), project, role)
        exact_role_url(access[field], role, 'postgresql' if field == 'IDENTITY_CURRENT_SESSION_DATABASE_URL' else None,
                       explicit_port=field == 'IDENTITY_CURRENT_SESSION_DATABASE_URL')
    directory = deepcopy(runtime['directory'])
    cors = strict(directory.get('CORS_ORIGINS', '[]'))
    if type(cors) is not list or len(cors) != len(set(cors)) or 'https://scribeswell.com' not in cors: refuse()
    directory['CORS_ORIGINS'] = json.dumps(list(dict.fromkeys([*cors, 'https://leave.machon.io'])))
    directory['APP_URL_LEAVE'] = 'https://leave.machon.io'
    directory['APP_PUBLISH_LEAVE'] = 'false'  # publication remains a later explicit action
    if len([route for route in gateway.get('routes', []) if route.get('id') == 'directory']) != 1:
        refuse('leave_hosted_directory_route_missing_or_duplicate')
    if any(route.get('id') == 'leave' for route in gateway.get('routes', [])): refuse('leave_hosted_route_already_present')
    manifest = strict((ROOT/'apps/leave/deployment/manifest.json').read_bytes())
    from render_gateway import routes
    route = routes(manifests=[manifest])[0]
    candidate_gateway = deepcopy(gateway); candidate_gateway['routes'].append(route)
    for route in candidate_gateway['routes']:
        if route.get('id') == 'directory':
            cors_plugin = route.get('plugins', {}).get('cors')
            if not cors_plugin: refuse('leave_hosted_directory_route_missing')
            allowed = cors_plugin['allow_origins'].split(',')
            cors_plugin['allow_origins'] = ','.join(dict.fromkeys([*allowed, 'https://leave.machon.io']))
    if bindings['source_revision'] and not re.fullmatch('[a-f0-9]{40}', bindings['source_revision']): refuse()
    output = Path(output)
    if not output.is_absolute() or output != output.resolve(): refuse()
    # No output effects until every source/input/credential/topology check passed.
    output.mkdir(mode=0o700, exist_ok=False)
    for variant in ('candidate', 'recovery'): (output/variant).mkdir(mode=0o700)
    for name, env in runtime.items():
        save(output/'recovery'/(name+'.env'), mechanics.env_text(env))
        save(output/'candidate'/(name+'.env'), mechanics.env_text(access if name == 'access' else directory if name == 'directory' else env))
    save(output/'candidate/leave.env', mechanics.env_text(leave_env))
    save(output/'leave-migrations.env', mechanics.env_text(migration_env))
    candidate_compose = deepcopy(compose)
    for name in SERVICES-{'gateway'}: candidate_compose['services'][name]['env_file'] = [{'path': str(output/'candidate'/(name+'.env')), 'format': 'raw'}]
    candidate_compose['services']['leave'] = {'image': leave['image'], 'env_file': [{'path': str(output/'candidate/leave.env'), 'format': 'raw'}], 'restart': 'unless-stopped', 'read_only': True, 'tmpfs': ['/tmp'], 'stop_grace_period': '30s', 'logging': {'driver': 'json-file', 'options': {'max-size': '10m', 'max-file': '3'}}, 'cap_drop': ['ALL'], 'security_opt': ['no-new-privileges:true'], 'healthcheck': {'test': ['CMD', '/opt/python/bin/python3.15', '-c', "import urllib.request;urllib.request.urlopen('http://127.0.0.1:8000/health',timeout=3)"], 'interval': '10s', 'timeout': '5s', 'retries': 12}}
    candidate_compose['services']['gateway']['volumes'][mount] = str(output/'candidate/apisix.yaml')+':/usr/local/apisix/conf/apisix.yaml:ro'
    save(output/'candidate/compose.json', candidate_compose); save(output/'candidate/apisix.yaml', json.dumps(candidate_gateway, indent=2)+'\n#END\n')
    save(output/'recovery/compose.json', compose); save(output/'recovery/apisix.yaml', raw_gateway)
    save(output/'retained-frontend.json', frontend)
    missing = [key for key, item in bindings.items() if not isinstance(item, str) or not item.strip()]
    plan = {'schema_version': 1, 'status': 'blocked-on-production-bindings', 'activation_authorized': False,
            'profile': PROFILE, 'observed_owner_heads': {'identity': IDENTITY, 'access': ACCESS},
            'source_binding_sha256': SOURCE_BINDING, 'retained_frontend': frontend,
            'migration_groups': ['leave-owned'], 'migration_image': leave['migration_image'],
            'bindings': bindings, 'missing_bindings': missing,
            'invocation_constraints': ['new controlled window and backup including saved Studies', 'fresh owner e1_profile.verify head for identity and access in frozen carrier', 'Leave-only migration with UID65532 private evidence before activation', 'failed or uncertain migration blocks activation; reconcile ledger and report before retry', 'source-check PYTHONPATH and disabled SQLAlchemy C extensions from qualified carrier', 'gateway non-secret config.yaml umask022; candidate/apisix.yaml requires0640 and gateway group636 at authorized target installation; preserve existing TLS custody', 'force recreate selected API containers and await actual served TLS/authentication boundaries', 'publish only independent Leave artifact after explicit activation approval'],
            'recovery': 'retain current hosted owners/PtS/Content/Studies data; restore retained code/config only after compatibility checks; no downgrade or old dump restore',
            'files': {p.relative_to(output).as_posix(): digest(p) for p in sorted(output.rglob('*')) if p.is_file()},
            'inputs': value}
    save(output/'leave-hosted-plan.json', plan)
    return plan
