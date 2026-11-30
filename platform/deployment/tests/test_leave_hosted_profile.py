"""Hosted histories must never select ordinary shared migration groups."""
import importlib.util
import json
import os
import shutil
from pathlib import Path
import sys
import tempfile
import unittest
from copy import deepcopy
from unittest.mock import patch

DEPLOYMENT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(DEPLOYMENT))
import release


class HostedLeave(unittest.TestCase):
    def adapter(self):
        import leave_hosted
        return leave_hosted

    def require_retained_source(self):
        if not self.adapter().FROZEN.is_dir():
            self.skipTest('Historical hosted Leave test requires the retained owner checkout')

    def require_retained_tools(self):
        self.require_retained_source()
        if not (self.adapter().ROOT/'services/access/.venv/bin/python').is_file():
            self.skipTest('Historical hosted Leave test requires the retained Python interpreter')

    def test_actual_hosted_mapping_is_explicit_and_source_bound(self):
        self.require_retained_source()
        adapter = self.adapter()
        selected = adapter.owner_binding()
        self.assertEqual(selected['profile'], 'hosted-e1-v1')
        self.assertEqual(selected['identity_revision'], 'identity_0031_e1_hosted')
        self.assertEqual(selected['access_revision'], 'access_0020_hosted')
        self.assertEqual(len(selected['sources']), 623)

    def test_only_leave_migration_selected_for_hosted_preparation(self):
        with patch.dict(os.environ, RELEASE_PROFILE='leave-pilot'):
            groups = release.load_registry()['migration_groups']
        self.assertEqual([g['id'] for g in self.adapter().migration_groups(groups)], ['leave-owned'])
        self.assertGreater(len(groups), 1)

    def test_hosted_proof_missing_or_wrong_history_refuses(self):
        adapter = self.adapter()
        for adoption in ({}, {'profile': 'unknown'}, {'profile': 'hosted-e1-v1', 'identity_revision': 'identity_0030', 'access_revision': 'access_0019'}):
            with self.subTest(adoption=adoption), self.assertRaises(ValueError):
                adapter.qualified_adoption(adoption)

    def test_frozen_source_drift_refuses(self):
        adapter = self.adapter()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            with self.assertRaises(ValueError):
                adapter.owner_binding(root)

    def test_archived_helpers_leave_current_tls_imports_intact(self):
        from tls import renew

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            entry = root/'apps/scribeswell/deployment/studies_rollout.py'
            entry.parent.mkdir(parents=True)
            entry.write_text('from tls.renew import save as durable_save\n')
            modules = root/'platform/deployment/tls'
            modules.mkdir(parents=True)
            (modules/'__init__.py').touch()
            (modules/'renew.py').write_text("def save():\n    return 'fixture archive'\n")
            with patch.object(self.adapter(), 'FROZEN', root):
                mechanics = self.adapter().frozen_mechanics()

        self.assertIs(sys.modules['tls.renew'], renew)
        self.assertEqual(mechanics.durable_save(), 'fixture archive')

    def test_changed_present_frozen_source_refuses_before_preparation_output(self):
        self.require_retained_tools()
        adapter = self.adapter()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); inputs = self.target(root); overlay = root/'owner-overlay'
            pins = adapter.owner_binding()['sources']
            for name in pins:
                destination = overlay/name; destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(adapter.FROZEN/name, destination)
            self.assertEqual(adapter.owner_binding(overlay)['source_binding_sha256'], adapter.SOURCE_BINDING)
            present = overlay/'services/access/main.py'
            present.write_bytes(present.read_bytes()+b'\n# isolated synthetic drift\n')
            original = adapter.owner_binding
            with patch.object(adapter, 'owner_binding', side_effect=lambda: original(overlay)):
                with self.assertRaisesRegex(ValueError, 'leave_hosted_frozen_closure_changed'):
                    adapter.prepare(inputs, root/'prepared')
            self.assertFalse((root/'prepared').exists())

    def test_whole_registry_hosted_invocation_refuses_before_effects(self):
        spec = importlib.util.spec_from_file_location('hosted_leave_host', DEPLOYMENT/'host-release.py')
        host = importlib.util.module_from_spec(spec); spec.loader.exec_module(host)
        with tempfile.TemporaryDirectory() as directory:
            config = Path(directory)/'config.json'
            config.write_text(json.dumps({'owner_profile': 'hosted-e1-v1'}))
            with patch.object(host, 'load_manifests') as manifests, patch.object(host, 'execute') as execute:
                with self.assertRaisesRegex(ValueError, 'hosted_leave_prepared_invocation_required'):
                    host.deploy('production', 'a'*40, Path('unused'), config, Path(directory)/'attempt', Path('unused'))
                manifests.assert_not_called(); execute.assert_not_called()

    def reference(self, root, name, value, raw=False):
        path = root/name
        path.write_text(value if raw else json.dumps(value)); path.chmod(0o600)
        return {'path': str(path), 'sha256': self.adapter().digest(path)}

    def qualification(self, root):
        adapter = self.adapter()
        target = {'run_id': 'leave-hosted-'+'a'*32, 'container_id': 'a'*64, 'native_image_id': adapter.NATIVE_IMAGE, 'nonce': 'b'*64, 'port': 55555}
        def evidence(name, value): return self.reference(root, name+'.json', value)
        python = (adapter.ROOT/'services/access/.venv/bin/python').resolve()
        provider = evidence('provider', {'Id': 'c'*64, 'Image': adapter.AUTH_IMAGE, 'NetworkMode': 'container:'+target['container_id']})
        tools = evidence('tools', {'python_executable': str(python), 'python_sha256': adapter.digest(python), 'python_version': '3.15.0', 'packages': adapter.PACKAGES, 'provider_inspection': provider})
        success = {'complete': True, 'outcome_requires_reconciliation': False, 'owners': {'leave': {'before': [], 'revision': '0002_selection', 'status': 'succeeded'}}}
        evidence_by_stage = {
            'hosted-history-and-reference': {'owner-native': evidence('owner', {'schema_version': 1, 'profile': adapter.PROFILE, 'identity_head': adapter.IDENTITY, 'access_head': adapter.ACCESS, 'canonical_migrations_executed': False, 'activation_allowed': False, 'reference_sha256': adapter.REFERENCE, 'source_sha256': adapter.owner_execution_sources(), 'steps': [{'label': 'source-custody-preserved', 'status': 'passed'}], 'complete': True}), 'container': evidence('container', {'Id': target['container_id'], 'Image': adapter.NATIVE_IMAGE, 'NetworkSettings': {'Ports': {'5432/tcp': [{'HostIp': '127.0.0.1', 'HostPort': str(target['port'])}]}}})},
            'leave-migration-failure-repeat-recovery': {key: evidence(key, success) for key in ('leave-upgrade', 'leave-repeat', 'leave-recovery')} | {'leave-failure': evidence('failure', {'complete': False, 'outcome_requires_reconciliation': True, 'owners': {'leave': {'status': 'failed'}}}), 'blocked': evidence('blocked', {'activated': False, 'code': 'migration_failed'})},
            'leave-admission-selection-audit': {'http-and-audit': evidence('selection', {'selection': {'status': 'committed', 'result': {'command': 'select_organization', 'org_id': 'synthetic-org'}}, 'admission': {'organizations': [{'org_id': 'synthetic-org', 'membership_id': '1'}]}, 'audit': [['leave.organization_context_selected', 1, 1]]}), 'owner-commands': evidence('commands', [{'command': 'synthetic-unit-fixture'}])},
            'current-session-and-preferences': {'http': evidence('session', {'session': dict.fromkeys(('account_id', 'session_id', 'credential_expires_at', 'observed_at'), 'synthetic'), 'preferences': {'preferred_locale': 'pt'}, 'revoked_session_status': 401, 'provider_image': adapter.AUTH_IMAGE})},
            'dedicated-key-and-cross-scope-denial': {'actual-denials': evidence('denials', adapter.OBSERVATIONS['dedicated-key-and-cross-scope-denial'])},
        }
        stages = {name: self.reference(root, name+'.json', {'stage': name, 'status': 'passed', 'fixture': target,
                  'execution_tools': tools,
                  'consumer_sources_sha256': adapter.binding(adapter.consumer_sources()), 'observations': observations, 'evidence': evidence_by_stage[name]})
                  for name, observations in adapter.OBSERVATIONS.items()}
        proof = {'schema_version': 1, 'profile': adapter.PROFILE, 'identity_revision': adapter.IDENTITY,
                 'access_revision': adapter.ACCESS, 'owner_reference_sha256': adapter.REFERENCE,
                 'source_binding_sha256': adapter.SOURCE_BINDING, 'consumer_sources': adapter.consumer_sources(), 'stages': stages}
        adoption = {key: proof[key] for key in ('profile', 'identity_revision', 'access_revision', 'owner_reference_sha256', 'source_binding_sha256')}
        return adoption|{'mode': 'already-compatible', 'qualification': self.reference(root, 'qualification.json', proof)}

    def target(self, root):
        adapter = self.adapter(); images = adapter.retained_images()
        compose = {'name': 'agriplatform-production', 'services': {name: {'image': images[name], 'env_file': ['/retained/'+name+'.env']} for name in adapter.SERVICES}}
        compose['services']['gateway']['volumes'] = ['/retained/apisix.yaml:/usr/local/apisix/conf/apisix.yaml:ro']
        gateway = {'routes': [
            {'id': 'directory', 'uris': ['/directory/*'], 'plugins': {'cors': {'allow_origins': 'https://scribeswell.com'}}},
            {'id': 'pts', 'plugins': {'cors': {'allow_headers': 'Authorization,If-None-Match', 'expose_headers': 'ETag'}}},
            {'id': 'scribeswell-studies', 'uris': ['/scribeswell/api/studies/*']}],
            'ssls': [{'id': 'api', 'snis': ['api.scribeswell.com']}, {'id': 'pts-files', 'snis': ['files.pts.scribeswell.com']}]}
        def db(role, scheme='postgresql'): return f'{scheme}://{role}:private@db.fixture.supabase.co:5432/postgres?sslmode=require'
        values = {'access': {'SUPABASE_URL': 'https://fixture.supabase.co', 'IDENTITY_CURRENT_SESSION_DATABASE_URL': db('identity_current_session_runtime'), 'PTS_SERVICE_KEY': 'p'*40,
                             'STUDIES_ENROLLMENT_ENABLED': 'false', 'STUDIES_ACCESS_MODE': 'bounded-private', 'STUDIES_ALLOWED_ACCOUNT_ID': 'retained-account'},
                  'directory': {'CORS_ORIGINS': '["https://scribeswell.com"]', 'APP_PUBLISH_LEAVE': 'false'},
                  'scribeswell': {'SCRIBESWELL_STUDIES_ENABLED': 'true', 'SCRIBESWELL_STUDIES_SERVICE_KEY': 's'*40},
                  'pts': {'PTS_FILE_ORIGIN': 'https://files.pts.scribeswell.com', 'PTS_SERVICE_KEY': 'p'*40},
                  'content': {'CONTENT_SERVICE_POLICY_FILE': '/retained/policy.json', 'CONTENT_S3_SECRET_ACCESS_KEY': 'synthetic-literal$dollar'}}
        runtime = {name: self.reference(root, name+'.env', ''.join(k+'='+v+'\n' for k,v in env.items()), raw=True) for name, env in values.items()}
        leave_env = {'LEAVE_DATABASE_URL': db('leave_runtime', 'postgresql+psycopg'), 'LEAVE_ACCESS_ORIGIN': 'http://access:8000', 'LEAVE_SERVICE_KEY': 'l'*40, 'LEAVE_CURRENT_SESSION_SERVICE_KEY': 'c'*40, 'LEAVE_PREFERENCES_SERVICE_KEY': 'i'*40}
        return {'schema_version': 1, 'adoption': self.qualification(root),
                'retained': {'compose': self.reference(root, 'compose.json', compose), 'gateway': self.reference(root, 'gateway.json', gateway), 'runtime': runtime,
                             'frontend_identity': self.reference(root, 'frontend.json', {'publication': 'scribeswell', 'frontend_bases': {'pts': '/pts/', 'scribeswell': '/'}, 'sha': '7'*40, 'release_attempt': '2026110501-1'})},
                'leave': {'image': 'leave@sha256:'+'a'*64, 'migration_image': 'leave-owned@sha256:'+'b'*64,
                          'runtime': self.reference(root, 'leave.env', ''.join(k+'='+v+'\n' for k,v in leave_env.items()), raw=True),
                          'migration_env': self.reference(root, 'leave-migrations.env', 'SUPABASE_URL=https://fixture.supabase.co\nLEAVE_MIGRATION_DATABASE_URL='+db('leave_migrator', 'postgresql+psycopg')+'\n', raw=True),
                          'access_runtime_additions': {'IDENTITY_PREFERENCES_DATABASE_URL': db('identity_preferences_runtime')}},
                'bindings': {key: None for key in ('source_revision', 'site', 'provider', 'pilot', 'recovery', 'catalog')}}

    def test_preparation_preserves_retained_studies_pts_frontend_and_recovery(self):
        self.require_retained_tools()
        adapter = self.adapter()
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory); inputs = self.target(root)
            before = deepcopy(inputs)
            plan = adapter.prepare(inputs, root/'prepared')
            self.assertFalse(plan['activation_authorized'])
            self.assertEqual(plan['migration_groups'], ['leave-owned'])
            self.assertEqual(set(plan['missing_bindings']), set(inputs['bindings']))
            candidate = json.loads((root/'prepared/candidate/compose.json').read_text())
            self.assertEqual(set(candidate['services']), adapter.SERVICES|{'leave'})
            original = json.loads(Path(inputs['retained']['compose']['path']).read_text())
            recovery = json.loads((root/'prepared/recovery/compose.json').read_text())
            self.assertEqual(recovery, original)
            old_gateway = json.loads(Path(inputs['retained']['gateway']['path']).read_text())
            gateway = adapter.strict((root/'prepared/candidate/apisix.yaml').read_text().removesuffix('#END\n'))
            self.assertEqual(next(row for row in old_gateway['routes'] if row['id']=='pts'), next(row for row in gateway['routes'] if row['id']=='pts'))
            self.assertEqual(old_gateway['ssls'], gateway['ssls'])
            leave_route = next(row for row in gateway['routes'] if row['id']=='leave')
            self.assertEqual(leave_route['host'], 'api.scribeswell.com')
            self.assertEqual(leave_route['vars'], [['scheme','==','https']])
            for name in adapter.SERVICES-{'gateway'}|{'leave'}:
                self.assertEqual(candidate['services'][name]['env_file'], [{'path': str(root/'prepared/candidate'/(name+'.env')), 'format': 'raw'}])
            self.assertIn('synthetic-literal$dollar', (root/'prepared/candidate/content.env').read_text())
            self.assertEqual((root/'prepared/candidate/pts.env').read_bytes(), Path(inputs['retained']['runtime']['pts']['path']).read_bytes())
            self.assertEqual((root/'prepared/candidate/scribeswell.env').read_bytes(), Path(inputs['retained']['runtime']['scribeswell']['path']).read_bytes())
            access = adapter.frozen_mechanics().environment((root/'prepared/candidate/access.env').read_text())
            self.assertEqual(access['STUDIES_ENROLLMENT_ENABLED'], 'false')
            self.assertIn('IDENTITY_PREFERENCES_DATABASE_URL', access)
            self.assertEqual(inputs, before)
            with self.assertRaises(FileExistsError): adapter.prepare(inputs, root/'prepared')

    def test_invented_truncated_stale_and_cross_target_qualification_refuse(self):
        self.require_retained_tools()
        adapter = self.adapter()
        for change in ('boolean', 'truncated', 'stale-source', 'wrong-image', 'mixed-target', 'changed-evidence', 'duplicate-key'):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                root = Path(directory); adoption = self.qualification(root)
                proof_path = Path(adoption['qualification']['path']); proof = json.loads(proof_path.read_text())
                name = next(iter(proof['stages'])); stage_path = Path(proof['stages'][name]['path']); stage = json.loads(stage_path.read_text())
                if change=='boolean': stage = {'stage': name, 'status': 'passed'}
                elif change=='truncated': proof['stages'].pop(name)
                elif change=='stale-source': proof['consumer_sources'] = {}
                elif change=='wrong-image': stage['fixture']['native_image_id'] = 'sha256:'+'f'*64
                elif change=='mixed-target': stage['fixture']['nonce'] = 'f'*64
                elif change=='changed-evidence': Path(next(iter(stage['evidence'].values()))['path']).write_text('changed')
                elif change=='duplicate-key': stage_path.write_text('{"stage":"a","stage":"b"}')
                if change not in ('duplicate-key',): stage_path.write_text(json.dumps(stage))
                proof['stages'].get(name, {})['sha256'] = adapter.digest(stage_path)
                proof_path.write_text(json.dumps(proof)); adoption['qualification']['sha256'] = adapter.digest(proof_path)
                with self.assertRaises(ValueError): adapter.qualified_adoption(adoption)

    def test_preparation_refusals_have_no_output_effect(self):
        self.require_retained_tools()
        adapter = self.adapter()
        for change in ('missing-service', 'wrong-image', 'relative-env', 'studies-off', 'enrollment-on', 'unsafe-migration', 'reused-key', 'missing-preferences', 'privileged-addition', 'bad-source'):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                root = Path(directory); inputs = self.target(root)
                def rewrite(reference, update):
                    path = Path(reference['path']); value = json.loads(path.read_text()); update(value)
                    path.write_text(json.dumps(value)); reference['sha256'] = adapter.digest(path)
                def append(reference, text):
                    path = Path(reference['path']); path.write_text(path.read_text()+text); reference['sha256'] = adapter.digest(path)
                if change=='missing-service': rewrite(inputs['retained']['compose'], lambda value: value['services'].pop('pts'))
                elif change=='wrong-image': rewrite(inputs['retained']['compose'], lambda value: value['services']['pts'].update(image='old@sha256:'+'0'*64))
                elif change=='relative-env': rewrite(inputs['retained']['compose'], lambda value: value['services']['access'].update(env_file=['relative.env']))
                elif change=='studies-off':
                    r=inputs['retained']['runtime']['scribeswell']; p=Path(r['path']);p.write_text('SCRIBESWELL_STUDIES_ENABLED=false\n');r['sha256']=adapter.digest(p)
                elif change=='enrollment-on':
                    r=inputs['retained']['runtime']['access'];p=Path(r['path']);p.write_text(p.read_text().replace('STUDIES_ENROLLMENT_ENABLED=false','STUDIES_ENROLLMENT_ENABLED=true'));r['sha256']=adapter.digest(p)
                elif change=='unsafe-migration': append(inputs['leave']['migration_env'], 'IDENTITY_MIGRATION_DATABASE_URL=unexpected\n')
                elif change=='reused-key':
                    r=inputs['leave']['runtime'];p=Path(r['path']);p.write_text(p.read_text().replace('l'*40,'p'*40));r['sha256']=adapter.digest(p)
                elif change=='missing-preferences': inputs['leave']['access_runtime_additions']={}
                elif change=='privileged-addition': inputs['leave']['access_runtime_additions']['IDENTITY_MIGRATION_DATABASE_URL']='unexpected'
                else: inputs['bindings']['source_revision']='not-a-sha'
                with self.assertRaises(ValueError): adapter.prepare(inputs, root/'prepared')
                self.assertFalse((root/'prepared').exists())

    def test_actual_consumer_url_constraints_refuse_before_output(self):
        self.require_retained_tools()
        adapter = self.adapter()
        cases = ('runtime-native-scheme', 'migration-native-scheme', 'runtime-pooler-user', 'migration-pooler-user',
                 'session-sqlalchemy-scheme', 'session-no-port', 'session-zero-port', 'session-pooler-user', 'preferences-pooler-user')
        for change in cases:
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                root = Path(directory); inputs = self.target(root)
                if change.startswith('preferences'):
                    inputs['leave']['access_runtime_additions']['IDENTITY_PREFERENCES_DATABASE_URL'] = 'postgresql://identity_preferences_runtime.fixture:private@aws.pooler.supabase.com:5432/postgres?sslmode=require'
                else:
                    selected = inputs['leave']['runtime'] if change.startswith('runtime') else inputs['leave']['migration_env'] if change.startswith('migration') else inputs['retained']['runtime']['access']
                    path = Path(selected['path']); raw = path.read_text()
                    if change.endswith('native-scheme'): raw = raw.replace('postgresql+psycopg://', 'postgresql://')
                    elif change=='session-sqlalchemy-scheme': raw = raw.replace('postgresql://', 'postgresql+psycopg://')
                    elif change=='session-no-port': raw = raw.replace(':5432/', '/')
                    elif change=='session-zero-port': raw = raw.replace(':5432/', ':0/')
                    else:
                        role = 'leave_runtime' if change.startswith('runtime') else 'leave_migrator' if change.startswith('migration') else 'identity_current_session_runtime'
                        raw = raw.replace(role+':private@db.fixture.supabase.co', role+'.fixture:private@aws.pooler.supabase.com')
                    path.write_text(raw); selected['sha256'] = adapter.digest(path)
                with self.assertRaises(ValueError): adapter.prepare(inputs, root/'prepared')
                self.assertFalse((root/'prepared').exists())

    def test_directory_environment_and_gateway_route_refusals_precede_output(self):
        self.require_retained_tools()
        adapter = self.adapter()
        for change in ('cors-override', 'publication-override', 'missing-route', 'duplicate-route'):
            with self.subTest(change=change), tempfile.TemporaryDirectory() as directory:
                root = Path(directory); inputs = self.target(root)
                if change.endswith('override'):
                    ref = inputs['retained']['compose']; path = Path(ref['path']); value = json.loads(path.read_text())
                    value['services']['directory']['environment'] = {'CORS_ORIGINS': '["https://scribeswell.com"]'} if change=='cors-override' else {'APP_PUBLISH_LEAVE': 'true'}
                else:
                    ref = inputs['retained']['gateway']; path = Path(ref['path']); value = json.loads(path.read_text())
                    route = next(row for row in value['routes'] if row['id']=='directory')
                    if change=='missing-route': value['routes'].remove(route)
                    else: value['routes'].append(deepcopy(route))
                path.write_text(json.dumps(value)); ref['sha256'] = adapter.digest(path)
                with self.assertRaises(ValueError): adapter.prepare(inputs, root/'prepared')
                self.assertFalse((root/'prepared').exists())

    def test_preparation_dependencies_bind_qualification(self):
        self.require_retained_tools()
        adapter = self.adapter()
        dependencies = ('platform/deployment/target_contract.py', 'platform/deployment/render_gateway.py', 'apps/leave/deployment/manifest.json')
        for name in dependencies:
            with self.subTest(source=name), tempfile.TemporaryDirectory() as directory:
                root = Path(directory); inputs = self.target(root)
                ref = inputs['adoption']['qualification']; path = Path(ref['path']); proof = json.loads(path.read_text())
                self.assertIn(name, proof['consumer_sources'])
                proof['consumer_sources'][name] = 'f'*64
                path.write_text(json.dumps(proof)); ref['sha256'] = adapter.digest(path)
                with self.assertRaisesRegex(ValueError, 'leave_hosted_qualification_stale'):
                    adapter.prepare(inputs, root/'prepared')
                self.assertFalse((root/'prepared').exists())

    def test_rehashed_bad_migration_reports_refuse_before_output(self):
        self.require_retained_tools()
        adapter = self.adapter()
        for change in ('incomplete', 'reconciliation-required', 'wrong-revision', 'activation-despite-failure'):
            with self.subTest(report=change), tempfile.TemporaryDirectory() as directory:
                root = Path(directory); inputs = self.target(root)
                proof_ref = inputs['adoption']['qualification']; proof_path = Path(proof_ref['path']); proof = json.loads(proof_path.read_text())
                stage_ref = proof['stages']['leave-migration-failure-repeat-recovery']; stage_path = Path(stage_ref['path']); stage = json.loads(stage_path.read_text())
                report_ref = stage['evidence']['blocked' if change=='activation-despite-failure' else 'leave-recovery']
                report_path = Path(report_ref['path']); report = json.loads(report_path.read_text())
                if change=='incomplete': report['complete'] = False
                elif change=='reconciliation-required': report['outcome_requires_reconciliation'] = True
                elif change=='wrong-revision': report['owners']['leave']['revision'] = '0001_baseline'
                else: report['activated'] = True
                report_path.write_text(json.dumps(report)); report_ref['sha256'] = adapter.digest(report_path)
                stage_path.write_text(json.dumps(stage)); stage_ref['sha256'] = adapter.digest(stage_path)
                proof_path.write_text(json.dumps(proof)); proof_ref['sha256'] = adapter.digest(proof_path)
                with self.assertRaises(ValueError): adapter.qualified_adoption(inputs['adoption'])
                with self.assertRaises(ValueError): adapter.prepare(inputs, root/'prepared')
                self.assertFalse((root/'prepared').exists())


if __name__ == '__main__':
    unittest.main()
