"""Acceptance of the hosted shared runtime release and its recovery boundary."""
from contextlib import ExitStack, redirect_stderr, redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'platform/deployment'))
import release
import retaining_release as coordinator


class RetainingRelease(unittest.TestCase):
    def test_owner_readback_requires_legacy_catalogue_and_pinned_provider_ca(self):
        heads = {name: ['fixture_head'] for name in (
            'access', 'content', 'identity', 'leave', 'people', 'pts', 'scribeswell_studies')}
        observed = {**heads, 'scribeswell': {'legacy_catalogue_sha256': 'a' * 64}}
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            identity, ca = root / 'reader', root / 'provider-ca.crt'
            identity.write_text('postgresql://shared_release_ledger_reader:synthetic@'
                                'db.fixture.supabase.co/postgres?sslmode=verify-full\n')
            ca.write_bytes(b'fixture CA')
            config = {'supabase_url': 'https://fixture.supabase.co', 'retaining_release': {
                'ledger_credentials': str(identity), 'ledger_ca': str(ca),
                'ledger_ca_sha256': coordinator.digest(ca.read_bytes())}}
            with (patch.object(coordinator, 'protected', side_effect=lambda path: path.stat()),
                  patch.object(coordinator.host, 'execute') as execute):
                identity.chmod(0o600)
                def read_after_ca_rotation(*_args, env, **_kwargs):
                    ca.write_bytes(b'rotated CA')
                    self.assertEqual(Path(env['PGSSLROOTCERT']).read_bytes(), b'fixture CA')
                    return SimpleNamespace(stdout=json.dumps({'managed_ledgers': heads,
                                                              'scribeswell': observed['scribeswell']}).encode())

                execute.side_effect = read_after_ca_rotation
                self.assertEqual(coordinator.owner_ledgers(config), observed)
                ca.write_bytes(b'fixture CA')
                execute.side_effect = None
                arguments = execute.call_args.args[0]
                env = execute.call_args.kwargs['env']
                self.assertFalse(Path(env['PGSSLROOTCERT']).exists())
                self.assertEqual(env['PGSSLMODE'], 'verify-full')
                self.assertIn('REPEATABLE READ READ ONLY', arguments[-1])
                self.assertIn('FROM release_verification.ledger_versions', arguments[-1])
                self.assertNotRegex(arguments[-1], r'FROM [a-z_]+\.alembic_version\b')
                self.assertIn('pg_catalog', env['PGOPTIONS'])

                for bad_state in (None, ['unexpected_adoption'], {'legacy_catalogue_sha256': 'invalid'}):
                    execute.return_value.stdout = json.dumps({'managed_ledgers': heads,
                                                              'scribeswell': bad_state}).encode()
                    with self.assertRaisesRegex(coordinator.Refusal, 'owner_ledger_unverified'):
                        coordinator.owner_ledgers(config)
                for bad_heads in ({key: value for key, value in heads.items() if key != 'people'},
                                  {**heads, 'scribeswell': ['unexpected_owner']}):
                    execute.return_value.stdout = json.dumps({'managed_ledgers': bad_heads,
                                                              'scribeswell': observed['scribeswell']}).encode()
                    with self.assertRaisesRegex(coordinator.Refusal, 'owner_ledger_unverified'):
                        coordinator.owner_ledgers(config)

                execute.reset_mock()
                ca.write_bytes(b'changed CA')
                with self.assertRaisesRegex(coordinator.Refusal, 'ledger_ca_unverified'):
                    coordinator.owner_ledgers(config)
                execute.assert_not_called()

    def test_production_build_selects_the_full_runtime_without_migrators(self):
        manifests = release.load_manifests(profile='hosted-retaining')
        registry = release.load_registry(profile='hosted-retaining')
        self.assertEqual({entry['id'] for entry in manifests},
                         {'access', 'content', 'directory', 'leave', 'people', 'pts', 'scribeswell'})
        self.assertEqual(registry['migration_groups'], [])
        import importlib.util
        spec = importlib.util.spec_from_file_location('retaining_preparation', ROOT / 'platform/deployment/prepare-runtime-bundles.py')
        preparation = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(preparation)
        self.assertIn('services/people', preparation.owners(ROOT, profile='hosted-retaining'))
        with (tempfile.TemporaryDirectory() as temporary, patch.object(preparation, 'run') as run,
              patch.object(preparation, 'sha256') as digest):
            owner = Path(temporary) / 'services/people'
            def create_bundle(arguments, *_):
                bundle = owner / 'runtime-bundle'
                bundle.mkdir(parents=True, exist_ok=True)
                (bundle / 'provenance.json').touch()
            run.side_effect = create_bundle
            digest.return_value.hexdigest.return_value = '0' * 64
            preparation.package_owner(Path(temporary), 'services/people', '/python', '/uv', '/cache')
            packaging = run.call_args_list[0].args[0]
            self.assertEqual([packaging[index + 1] for index, value in enumerate(packaging)
                              if value == '--owner-import'],
                             ['access_client.py', 'contracts.py', 'employment.py', 'repository.py'])
            self.assertNotIn('--output', packaging)

    def test_rollback_rebases_only_runtime_images_onto_current_gateway(self):
        from retaining_release import project
        images = {name: f'ghcr.io/fixture/platform/{name}@sha256:' + '1' * 64
                  for name in ('access', 'content', 'directory', 'leave', 'people', 'pts', 'scribeswell')}
        compose = {'name': 'agriplatform-production',
                   'services': {name: {'image': image} for name, image in images.items()}}
        compose['services']['gateway'] = {'image': 'fixture', 'volumes': ['current-tls-mount']}
        rollback = {**images, 'people': images['people'].replace('1' * 64, '2' * 64)}
        candidate = project(compose, rollback)
        self.assertEqual(candidate['services']['gateway'], compose['services']['gateway'])
        self.assertEqual(candidate['services']['people']['image'], rollback['people'])
        self.assertEqual(compose['services']['people']['image'], images['people'])
        with self.assertRaises(ValueError):
            project(compose, {name: image for name, image in rollback.items() if name != 'people'})

    def test_legacy_remote_commands_and_override_paths_are_rejected(self):
        from retaining_release import admit
        for command in ('', 'true', 'mkdir -p /srv/agriplatform/incoming', 'scp -t /srv/agriplatform',
                        'tar -xf saved.tar && python3 host-release.py', 'retaining-release --config saved.json'):
            with self.subTest(command=command), self.assertRaises(ValueError):
                admit(command, b'')
        with self.assertRaises(ValueError):
            admit('retaining-release', json.dumps({'action': 'rollback', 'config': 'saved.json'}).encode())

    def test_live_inventory_checks_immutable_identity_health_and_published_ports(self):
        images = {name: {f'fixture/{name}@sha256:' + 'a' * 64} for name in coordinator.HOSTED_RUNTIMES}
        gateway_image = 'fixture/gateway@sha256:' + 'a' * 64
        gateway_model = {'services': {'gateway': {'image': gateway_image}}}
        names = sorted(coordinator.SERVICES)
        id_by_name = {name: format(index, '064x') for index, name in enumerate(names, 1)}
        actual = 'sha256:' + '8' * 64
        files = {name: (index, Path('/private') / name)
                 for index, name in enumerate(('config.yaml', 'apisix.yaml'))}
        mounts = [{'Destination': '/usr/local/apisix/conf/' + name,
                   'Source': str(path), 'Type': 'bind', 'RW': False} for name, (_, path) in files.items()]
        private_network = coordinator.KDG_NETWORK['name']
        ingress = {'network': 'a' * 64, 'gateway': id_by_name['gateway'], 'api': 'b' * 64, 'web': 'c' * 64}
        rows = {}
        for name in names:
            gateway = name == 'gateway'
            labels = {'com.docker.compose.project': coordinator.PROJECT, 'com.docker.compose.service': name,
                      'com.docker.compose.oneoff': 'False'}
            rows[name] = [id_by_name[name], labels, gateway_image if gateway else next(iter(images[name])),
                          actual, 'running', 'fixture-start', False, None if gateway else 'healthy',
                          {coordinator.PROJECT + '_default': {}, **({private_network: {}} if gateway else {})},
                          {'9080/tcp': None, '9443/tcp': [{'HostIp': '0.0.0.0', 'HostPort': '443'},
                                                          {'HostIp': '::', 'HostPort': '443'}]}
                          if gateway else {'8000/tcp': None}, mounts if gateway else []]

        def docker(arguments):
            if arguments[0] == 'ps':
                return '\n'.join(row[0] for row in rows.values()).encode()
            self.assertIn('{{with index .State "Health"}}{{json .Status}}{{else}}null{{end}}', arguments[3])
            return b'\n'.join(json.dumps(row).encode() for row in rows.values())

        with (patch.object(coordinator, 'docker_read', side_effect=docker),
              patch.object(coordinator, 'image_id', return_value=actual),
              patch.object(coordinator.host, 'validate_kdg_ingress', return_value=ingress)):
            observed, projection = coordinator.observe(gateway_model, files, images)
            self.assertEqual(set(observed), coordinator.SERVICES)
            self.assertEqual(set(projection['gateway']['ports']), {'9443/tcp'})
            rows['gateway'][9]['9080/tcp'] = [{'HostIp': '0.0.0.0', 'HostPort': '9080'}]
            with self.assertRaisesRegex(ValueError, 'live_gateway_ports_changed'):
                coordinator.observe(gateway_model, files, images)
            rows['gateway'][9]['9080/tcp'] = None
            ipv4 = rows['gateway'][9]['9443/tcp'][0]
            ipv4['HostIp'] = '127.0.0.1'
            with self.assertRaisesRegex(ValueError, 'live_gateway_ports_changed'):
                coordinator.observe(gateway_model, files, images)
            ipv4['HostIp'] = '0.0.0.0'
            rows['people'][3] = 'sha256:' + 'f' * 64
            with self.assertRaisesRegex(ValueError, 'live_image_mismatch'):
                coordinator.observe(gateway_model, files, images)
            del rows['people']
            with self.assertRaisesRegex(ValueError, 'live_inventory_mismatch'):
                coordinator.observe(gateway_model, files, images)
            with self.assertRaisesRegex(ValueError, 'live_inventory_mismatch'):
                coordinator.observe(gateway_model, files, images, recovering=True)
            images['people'].add('fixture/people@sha256:' + 'b' * 64)
            self.assertIsNone(coordinator.observe(gateway_model, files, images, recovering=True)[0]['people']['id'])

    def test_production_shell_sends_only_the_strict_stdin_request(self):
        from test_wireguard import inputs
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'platform').symlink_to(ROOT / 'platform', target_is_directory=True)
            tools = root / 'bin'
            tools.mkdir()
            ssh = tools / 'ssh'
            ssh.write_text('#!/bin/bash\nset -eu\n[[ "${!#}" == retaining-release ]]\ncat > frame.json\n')
            ssh.chmod(0o755)
            for program in ('git', 'scp'):
                path = tools / program
                path.write_text('#!/bin/bash\nexit 73\n')
                path.chmod(0o755)
            selection = {'sha': 'a' * 40, 'images': {
                name: f'ghcr.io/fixture/platform/{name}@sha256:' + '1' * 64
                for name in coordinator.HOSTED_RUNTIMES}}
            (root / 'images.json').write_text(json.dumps(selection))
            token = 'fixture_token.private-only'
            env = {**os.environ, **inputs(), 'PATH': str(tools) + os.pathsep + os.environ['PATH'],
                   'DEPLOY_ENV': 'production', 'RELEASE_PROFILE': 'hosted-retaining',
                   'RELEASE_SHA': selection['sha'], 'REGISTRY_ACTOR': 'fixture', 'REGISTRY_TOKEN': token,
                   'GITHUB_RUN_ID': '123', 'GITHUB_RUN_ATTEMPT': '1',
                   'PUBLIC_SITE_ORIGIN': 'https://fixture.test', 'PUBLIC_API_ORIGIN': 'https://api.fixture.test',
                   'VITE_SUPABASE_URL': 'https://fixture.supabase.co',
                   'PUBLIC_PTS_FILE_ORIGIN': 'https://files.fixture.test'}
            result = subprocess.run(['bash', str(ROOT / 'platform/deployment/ci-deploy.sh')], cwd=root,
                                    env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn(token, result.stdout + result.stderr)
            request = coordinator.admit('retaining-release', (root / 'frame.json').read_bytes())
            self.assertEqual(request['release'], selection)
            self.assertEqual(request['registry']['token'], token)
            self.assertEqual(request['public_target']['supabase_url'], env['VITE_SUPABASE_URL'])
            self.assertFalse((root / 'public-config.json').exists())
            self.assertIsNone(coordinator.admit('retaining-release-probe', b''))

    def test_installed_entry_dispatches_only_approved_commands(self):
        selection = {'sha': 'a' * 40, 'images': {
            name: f'ghcr.io/fixture/platform/{name}@sha256:' + '1' * 64
            for name in coordinator.HOSTED_RUNTIMES}}
        public = {key: f'https://{key}.fixture.test' for key in coordinator.PUBLIC_TARGET}
        deploy = {'schema_version': 1, 'action': 'deploy', 'release': selection, 'public_target': public}
        rollback = {'schema_version': 1, 'action': 'rollback', 'release_sha': selection['sha']}
        cases = [(['entry'], 'retaining-release-probe', {}, None, 0),
                 (['entry'], 'retaining-release', deploy, 'deploy', 0),
                 (['entry', 'request'], None, rollback, 'rollback', 0),
                 (['entry'], 'retaining-release', rollback, None, 1),
                 (['entry'], 'scp -t incoming', {}, None, 1)]
        for argv, command, request, action, status in cases:
            with (self.subTest(command=command, action=action),
                  patch.dict(os.environ, {} if command is None else {'SSH_ORIGINAL_COMMAND': command}, clear=True),
                  patch.object(sys, 'argv', argv),
                  patch.object(sys, 'stdin', SimpleNamespace(buffer=io.BytesIO(json.dumps(request).encode()))),
                  patch.object(coordinator.os, 'geteuid', return_value=0), patch.object(coordinator.os, 'umask'),
                  patch.object(coordinator.signal, 'signal'), patch.object(coordinator.signal, 'alarm'),
                  patch.object(coordinator, 'protected'),
                  patch.object(coordinator, 'host_config') as config,
                  patch.object(coordinator, 'operate', return_value={'status': 'fixture'}) as operate,
                  redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO())):
                self.assertEqual(coordinator.main(), status)
                if command == 'retaining-release-probe':
                    config.assert_called_once_with(coordinator.CONFIG)
                if action:
                    self.assertEqual(operate.call_args.args[0]['action'], action)
                else:
                    operate.assert_not_called()

    def test_compose_recreates_only_selected_runtime_services(self):
        with patch.object(coordinator.host, 'execute') as execute:
            coordinator.activate(Path('/fixture/model.json'), {'people'})
        command = execute.call_args.args[0]
        self.assertIn('--force-recreate', command)
        self.assertIn('--no-deps', command)
        self.assertEqual(command[-1], 'people')
        self.assertNotIn('gateway', command)

    def test_serving_verification_covers_both_pts_routes_and_public_scribeswell(self):
        from unittest.mock import call

        config = {'site': 'https://fixture.test', 'api': 'https://api.fixture.test',
                  'cert': '/test/api.pem', 'key': '/test/api.key',
                  'file_origins': {'pts': {'origin': 'https://files.fixture.test',
                    'frontend_origin': 'https://fixture.test', 'cert': '/test/files.pem', 'key': '/test/files.key'}}}
        routing = {'ssls': [{'id': name} for name in ('api', 'pts-files', 'kdg')],
                   'routes': [{'id': 'kdg-api'}, {'id': 'kdg-web'}]}
        with (patch.object(coordinator, 'read', return_value=b'fixture'),
              patch.object(coordinator.tls, 'certificate_settings', return_value=config),
              patch.object(coordinator.tls, 'gateway_certificate', return_value={'cert': 'fixture', 'key': 'fixture'}),
              patch.object(coordinator.tls, 'validate', return_value='leaf'),
              patch.object(coordinator.tls, 'verify_retry'),
              patch.object(coordinator.host, 'verify_kdg_gateway'),
              patch.object(coordinator, 'probe_route') as probe):
            coordinator.verify_serving(config, {'kdg_frontend': []}, routing)
            budget = probe.call_args.args[-1]
        self.assertIn(call(config['api'], 'leaf', '/scribeswell/api/bible/books', budget, status=200, cache=None),
                      probe.call_args_list)
        self.assertIn(call(config['api'], 'leaf', '/pts/api/poetry', budget, cors=config['site'], cache='no-store'),
                      probe.call_args_list)
        self.assertTrue(any(item.args[2].startswith('/api/files/') for item in probe.call_args_list))

    def test_artifact_reuse_pulls_the_exact_inventory_and_rejects_extra_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'separate-artifact'
            source.mkdir()
            selection = {'sha': 'a' * 40, 'images': {
                name: f'ghcr.io/fixture/platform/{name}@sha256:' + '8' * 64
                for name in coordinator.HOSTED_RUNTIMES}}
            (source / 'images.json').write_text(json.dumps(selection))
            docker = root / 'docker'
            docker.write_text('#!/bin/bash\nset -eu\n[[ "$1" == pull && "$#" == 2 ]]\nprintf "%s\\n" "$2" >> "$CALLS"\n')
            docker.chmod(0o755)
            env = {'PATH': str(root) + ':/usr/bin:/bin', 'CALLS': str(root / 'calls')}
            output = root / 'selected.json'
            command = [sys.executable, str(ROOT / 'platform/deployment/ci-build.py'), '--reuse',
                       '--artifact', str(source), '--profile', 'hosted-retaining',
                       '--repository', 'fixture/platform', '--sha', selection['sha'], '--output', str(output)]
            completed = subprocess.run(command, capture_output=True, env=env, timeout=10)
            self.assertEqual(completed.returncode, 0, completed.stderr)
            self.assertEqual(json.loads(output.read_text()), selection)
            self.assertCountEqual((root / 'calls').read_text().splitlines(), selection['images'].values())
            (source / 'host-release.py').write_text('unexpected executable artifact')
            (root / 'calls').unlink()
            failed = subprocess.run(command, capture_output=True, env=env, timeout=10)
            self.assertNotEqual(failed.returncode, 0)
            self.assertFalse((root / 'calls').exists())


class RetainingTransaction(unittest.TestCase):
    def setUp(self):
        files = tempfile.TemporaryDirectory()
        self.addCleanup(files.cleanup)
        self.root = Path(files.name)
        self.state, self.approvals = self.root / 'state', self.root / 'approvals'
        self.state.mkdir()
        self.approvals.mkdir()
        self.current = self.state / 'current.json'
        self.pending = self.state / 'release-pending.json'
        self.config_path = self.root / 'production.json'
        self.config = {'environment': 'production', 'state_dir': str(self.state),
                       'site': 'https://fixture.test', 'api': 'https://api.fixture.test',
                       'supabase_url': 'https://fixture.supabase.co',
                       'file_origins': {'pts': {'origin': 'https://files.fixture.test'}},
                       'shared_release_protocol': {'version': 'kdg-gateway-v1', 'bootstrap_evidence': '/private/old'},
                       'retaining_release': {'version': 1, 'repository': 'ghcr.io/fixture/platform',
                                             'approval_dir': str(self.approvals), 'ledger_credentials': '/private/ledger',
                                             'ledger_ca': '/private/provider-ca.crt', 'ledger_ca_sha256': '8' * 64}}
        coordinator.tls.save(self.config_path, self.config)
        self.predecessor = {'sha': 'b' * 40, 'images': {
            name: f'ghcr.io/fixture/platform/{name}@sha256:' + '1' * 64 for name in coordinator.HOSTED_RUNTIMES}}
        self.candidate = {'sha': 'c' * 40, 'images': {**self.predecessor['images'],
            'people': 'ghcr.io/fixture/platform/people@sha256:' + '2' * 64,
            'leave': 'ghcr.io/fixture/platform/leave@sha256:' + '3' * 64}}
        self.image_versions = self.predecessor['images'].copy()
        self.initial = self.root / 'gateway-release'
        self.initial.mkdir(mode=0o700)
        self.initial_compose = self.initial / 'compose.json'
        self.frontend = [{'path': name, 'bytes': 1, 'sha256': 'f' * 64} for name in
                         sorted({'index.html', 'sw.js', 'manifest.webmanifest', 'icon.svg', 'assets/app.js'})]
        self.pointer = {**self.predecessor, 'compose': str(self.initial_compose), 'kdg_frontend': self.frontend,
                        'images': {**self.predecessor['images'], 'leave-owned': 'historical tool image'}}
        coordinator.tls.save(self.current, self.pointer)
        self.routing = {'routes': [{'id': name} for name in sorted(coordinator.ROUTES)], 'ssls': []}
        coordinator.tls.save(self.initial / 'apisix.yaml', self.routing)
        coordinator.tls.save(self.initial / 'config.yaml', {})
        policy_path = self.root / 'content-service-policy.json'
        policy_path.write_text('synthetic-policy')
        self.env = self.root / 'people.env'
        self.env.write_text('private-fixture=unchanged\n')
        self.env.chmod(0o600)
        self.compose = {'name': coordinator.PROJECT,
                        'services': {name: {'image': image} for name, image in self.image_versions.items()},
                        'networks': {'default': {'enable_ipv6': True},
                                     coordinator.KDG_INGRESS: coordinator.KDG_NETWORK}}
        self.compose['services']['content']['volumes'] = [
            {'target': '/run/secrets/content-service-policy.json', 'source': str(policy_path), 'type': 'bind',
             'read_only': True}]
        self.compose['services']['people']['env_file'] = [{'path': str(self.env), 'format': 'raw'}]
        self.compose['services']['gateway'] = {
            'image': 'fixture/gateway@sha256:' + '1' * 64, 'networks': ['default', coordinator.KDG_INGRESS],
            'volumes': [f'{self.initial / name}:/usr/local/apisix/conf/{name}:ro'
                        for name in ('config.yaml', 'apisix.yaml')]}
        coordinator.tls.save(self.initial_compose, self.compose)
        self.ledgers = {name: ['fixture_head'] for name in coordinator.LEDGERS}
        self.ledgers.update(leave=['0006_draft_input_version'], people=['0002_employment'],
                            access=['access_0020_hosted'], identity=['identity_0031_e1_hosted'],
                            scribeswell={'legacy_catalogue_sha256': 'a' * 64})
        self.effects = []
        self.kdg_web_identity = 'kdg web'
        self.fail_serving = False
        patches = ExitStack()
        self.addCleanup(patches.close)
        for name, replacement in {
            'protected': lambda path, **_: path.stat(), 'require_compose': lambda: None,
            'compose_inventory': lambda *args: None, 'observe': self.observe,
            'owner_ledgers': lambda _: self.ledgers, 'verify_serving': self.verify_serving,
            'prepare_images': lambda *_: None, 'activate': self.activate,
        }.items():
            patches.enter_context(patch.object(coordinator, name, side_effect=replacement))
        patches.enter_context(patch.object(coordinator.host, 'validate_content_policy'))
        self.supervisor = patches.enter_context(patch.object(coordinator.host, 'supervisor_events', return_value={}))
        result = self.run_action('inspect')
        self.approval = {key: value for key, value in result.items() if key in (
            'predecessor', 'host_config_sha256', 'model_sha256', 'routes_sha256', 'kdg_frontend_sha256', 'ledgers')}
        references = {}
        evidence_dir = self.approvals / 'evidence'
        evidence_dir.mkdir()
        for label in ('candidate_compatibility', 'predecessor_compatibility', 'owner_migration_readback'):
            evidence = json.dumps({'synthetic_test': label}).encode()
            references[label] = coordinator.digest(evidence)
            coordinator.tls.atomic(evidence_dir / (references[label] + '.json'), evidence)
        self.approval.update(schema_version=1, environment='production', candidate=self.candidate,
                             evidence=references)
        self.approval_path = self.approvals / (self.candidate['sha'] + '.json')
        coordinator.tls.save(self.approval_path, self.approval)

    def run_action(self, action, **fields):
        request = {'schema_version': 1, 'action': action, **fields}
        request = coordinator.admit('retaining-release', json.dumps(request).encode(), operator=True)
        return coordinator.operate(request, coordinator.registry.Control(), config_path=self.config_path)

    def active_pointer(self):
        return json.loads(self.current.read_text())

    def observe(self, compose, binds, allowed, *, recovering=False):
        services = {}
        for name, image in self.image_versions.items():
            if image not in allowed[name] and not (recovering and image is None and len(allowed[name]) > 1):
                raise ValueError('unexpected synthetic live service')
            services[name] = {'id': image, 'started': image, 'image': image, 'healthy': image is not None}
        services['gateway'] = {'id': 'retained gateway', 'image': compose['services']['gateway']['image'],
                               'healthy': True}
        return services, {'gateway': [str(path) for _, path in binds.values()],
                          'ingress': {'network': 'retained ingress', 'api': 'kdg api', 'web': self.kdg_web_identity}}

    def verify_serving(self, config, pointer, routing, *, shared_routes=True):
        if self.fail_serving and self.effects and shared_routes:
            raise coordinator.Refusal('synthetic_probe_failed')

    def activate(self, path, names):
        self.assertTrue(self.pending.exists())
        compose = json.loads(path.read_text())
        self.effects.append(set(names))
        for name in names:
            self.image_versions[name] = compose['services'][name]['image']

    def test_exact_deploy_and_rollback_retain_current_tls_and_refuse_replay(self):
        self.run_action('deploy', release=self.candidate)
        self.assertFalse(self.pending.exists())
        self.assertEqual(self.active_pointer()['sha'], self.candidate['sha'])
        self.assertEqual(self.image_versions, self.candidate['images'])

        # An intervening TLS adoption may replace only gateway bind source paths.
        active = self.active_pointer()
        adopted = self.root / 'renewed'
        adopted.mkdir(mode=0o700)
        renewed = json.loads(Path(active['compose']).read_text())
        renewed['services']['gateway']['volumes'] = [
            f'{adopted / name}:/usr/local/apisix/conf/{name}:ro'
            for name in ('config.yaml', 'apisix.yaml')]
        coordinator.tls.save(adopted / 'compose.json', renewed)
        coordinator.tls.save(adopted / 'apisix.yaml', self.routing)
        coordinator.tls.save(adopted / 'config.yaml', {})
        coordinator.tls.save(self.current, {**active, 'compose': str(adopted / 'compose.json')})
        self.run_action('rollback', release_sha=self.candidate['sha'])
        self.assertEqual(self.active_pointer()['sha'], self.predecessor['sha'])
        restored = json.loads(Path(self.active_pointer()['compose']).read_text())
        self.assertEqual(restored['services']['gateway'], renewed['services']['gateway'])
        self.assertEqual(self.active_pointer()['kdg_frontend'], self.frontend)
        self.assertEqual(self.image_versions, self.predecessor['images'])
        self.assertEqual(self.effects, [{'leave', 'people'}, {'leave', 'people'}])
        with self.assertRaisesRegex(ValueError, 'deploy_selection_unapproved_or_used'):
            self.run_action('deploy', release=self.candidate)

    def test_stale_model_and_ledger_or_foreign_pending_refuse_before_activation(self):
        original = self.ledgers
        for owner, state in (('people', ['unknown']), ('scribeswell', {'legacy_catalogue_sha256': 'b' * 64})):
            with self.subTest(owner=owner):
                self.ledgers = {**original, owner: state}
                with self.assertRaisesRegex(ValueError, 'owner_ledger_approval_stale'):
                    self.run_action('deploy', release=self.candidate)
        self.ledgers = original
        self.env.write_text('private-fixture=drifted\n')
        with self.assertRaisesRegex(ValueError, 'retaining_approval_stale'):
            self.run_action('deploy', release=self.candidate)
        coordinator.tls.save(self.pending, None)
        with self.assertRaisesRegex(ValueError, 'host_operation_record_invalid'):
            self.run_action('deploy', release=self.candidate)
        coordinator.tls.save(self.pending, {'kind': 'another-release'})
        with self.assertRaisesRegex(ValueError, 'shared_release_pending'):
            self.run_action('deploy', release=self.candidate)
        with self.assertRaisesRegex(ValueError, 'foreign_pending_operation'):
            self.run_action('reconcile', release_sha=self.candidate['sha'], daemon_settled=True,
                            target='predecessor')
        self.assertEqual(self.effects, [])
        self.assertEqual(self.active_pointer(), self.pointer)

    def test_failed_serving_keeps_journal_until_verified_reconciliation(self):
        self.supervisor.return_value = {'forced_termination': ['fixture previous id']}
        self.fail_serving = True
        with self.assertRaisesRegex(ValueError, 'synthetic_probe_failed'):
            self.run_action('deploy', release=self.candidate)
        self.assertEqual(self.active_pointer(), self.pointer)
        journal = json.loads(self.pending.read_text())
        self.assertEqual(journal['phase'], 'verifying')
        self.assertEqual(journal['failure'], 'synthetic_probe_failed')
        self.fail_serving = False
        self.image_versions['people'] = None
        self.run_action('reconcile', release_sha=self.candidate['sha'], daemon_settled=True,
                        target='predecessor')
        self.assertEqual(self.image_versions, self.predecessor['images'])
        self.assertFalse(self.pending.exists())
        self.assertEqual(self.active_pointer()['sha'], self.predecessor['sha'])
        self.assertEqual(self.effects, [{'leave', 'people'}, {'leave', 'people'}])
        receipt = json.loads(Path(self.active_pointer()['evidence']).read_text())
        self.assertEqual(receipt['attempt_history'][0]['failure'], 'synthetic_probe_failed')
        self.assertEqual(receipt['attempt_history'][0]['supervisor'], self.supervisor.return_value)

    def test_ci_target_mismatch_refuses_before_activation(self):
        public = {key: self.config[key] for key in ('site', 'api', 'supabase_url')}
        public.update(pts_file_origin=self.config['file_origins']['pts']['origin'],
                      supabase_url='https://other.supabase.co')
        with self.assertRaisesRegex(ValueError, 'public_target_mismatch'):
            self.run_action('deploy', release=self.candidate, public_target=public)
        self.assertEqual(self.effects, [])
        self.assertFalse(self.pending.exists())

    def test_post_activation_ledger_drift_leaves_recovery_intent(self):
        original_activate = self.activate

        def drift_after_activation(path, services):
            original_activate(path, services)
            self.ledgers['people'] = ['unexpected_head']

        with patch.object(coordinator, 'activate', side_effect=drift_after_activation):
            with self.assertRaisesRegex(ValueError, 'owner_ledger_changed_during_release'):
                self.run_action('deploy', release=self.candidate)
        self.assertEqual(self.active_pointer(), self.pointer)
        self.assertTrue(self.pending.exists())

    def test_post_activation_kdg_peer_change_leaves_recovery_intent(self):
        original_activate = self.activate

        def replace_peer(path, services):
            original_activate(path, services)
            self.kdg_web_identity = 'different kdg web'

        with patch.object(coordinator, 'activate', side_effect=replace_peer):
            with self.assertRaisesRegex(ValueError, 'retained_container_changed'):
                self.run_action('deploy', release=self.candidate)
        self.assertEqual(self.active_pointer(), self.pointer)
        self.assertTrue(self.pending.exists())
