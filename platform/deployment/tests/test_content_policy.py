"""Content's fixed private policy mount is qualified before migration/activation."""
import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import sys
import pytest
DEPLOY=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(DEPLOY))
import content_policy


def policy(tmp_path):
    path=tmp_path/'content-service-policy.json'
    path.write_text(json.dumps({'version':1,'services':[{'key':'fixture-secret','application_id':'pts','executor_actor_id':'11111111-1111-4111-8111-111111111111','operations':['read'],'scope_kinds':['application']}]}))
    path.chmod(0o600)
    return path


def uid65532(path):
    info=path.stat()
    return SimpleNamespace(st_mode=info.st_mode,st_uid=65532)


def test_fixed_readonly_mount_and_config_binding(tmp_path):
    path=policy(tmp_path)
    with patch.object(content_policy.os,'fstat',side_effect=lambda fd:uid65532(path)):
        mount=content_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':'/run/secrets/content-service-policy.json'})
        assert mount=={'type':'bind','source':str(path),'target':'/run/secrets/content-service-policy.json','read_only':True,'bind':{'create_host_path':False}}
        with pytest.raises(ValueError):content_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':'/tmp/arbitrary'})


def test_policy_denies_wrong_owner_permissions_symlinks_and_invalid_schema(tmp_path):
    path=policy(tmp_path)
    with pytest.raises(ValueError):content_policy.validate_policy(tmp_path,{})
    with patch.object(content_policy.os,'fstat',side_effect=lambda fd:uid65532(path)):
        path.chmod(0o644)
        with pytest.raises(ValueError):content_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':content_policy.TARGET})
    path.chmod(0o600)
    real=path.with_suffix('.retained');path.rename(real);path.symlink_to(real)
    with pytest.raises(ValueError):content_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':content_policy.TARGET})
    path.unlink();real.rename(path)
    value=json.loads(path.read_text());value['services'][0]['operations']=['*'];path.write_text(json.dumps(value))
    with patch.object(content_policy.os,'fstat',side_effect=lambda fd:uid65532(path)):
        with pytest.raises(ValueError):content_policy.validate_policy(tmp_path,{'CONTENT_SERVICE_POLICY_FILE':content_policy.TARGET})


def test_content_migration_helper_and_new_revision_are_release_bound():
    root=DEPLOY.parents[1]
    registry=json.loads((DEPLOY/'registry.json').read_text())
    group=next(group for group in registry['migration_groups'] if group['id']=='pts-owned')
    assert 'services/content-service/database-tools/owned_migration.py' in group['compatibility_inputs']
    assert 'services/content-service/migrations/versions/0005_owned_content.py' in group['compatibility_inputs']
    docker=(root/group['dockerfile']).read_text()
    assert 'COPY services/content-service/database-tools/ services/content-service/database-tools/' in docker


def test_content_manifest_owns_private_policy_and_removes_obsolete_access_authority():
    root=DEPLOY.parents[1]
    manifest=json.loads((root/'services/content-service/deployment/manifest.json').read_text())
    assert 'CONTENT_SERVICE_POLICY_FILE' in manifest['required_env']
    for obsolete in ('ACCESS_URL','PTS_SERVICE_KEY','CONTENT_SERVICE_KEY'):
        assert obsolete not in manifest['required_env']
        assert obsolete in manifest['forbidden_env']
    assert manifest['depends_on']==[]


@pytest.mark.parametrize('fault',['missing','mode','config','schema'])
def test_bad_content_policy_stops_before_migrations_or_activation(tmp_path,fault):
    import test_host
    harness=test_host.Host()
    config,public,manifests=harness.setup_target(tmp_path)
    path=tmp_path/'env/content-service-policy.json'
    if fault=='missing':path.unlink()
    elif fault=='mode':path.chmod(0o644)
    elif fault=='schema':path.write_text('{"version":1,"services":[{"arbitrary":"authority"}]}')
    else:
        env=tmp_path/'env/content.env'
        env.write_text(env.read_text().replace(content_policy.TARGET,'/tmp/policy.json'))
    with patch.object(test_host.host,'execute') as execute,patch.object(test_host.host,'render') as render,patch.object(test_host.host,'require_compose') as compose:
        with pytest.raises(ValueError):harness.deploy(tmp_path)
        execute.assert_not_called();render.assert_not_called();compose.assert_not_called()
    assert not (tmp_path/'state').exists()


def test_helper_and_new_revision_changes_invalidate_real_release_fingerprint(tmp_path):
    import test_host
    host=test_host.host
    registry=json.loads((DEPLOY/'registry.json').read_text())
    selected=next(group for group in registry['migration_groups'] if group['id']=='pts-owned')
    sources=[selected['dockerfile'],*selected['compatibility_inputs']]
    for name in sources:
        path=tmp_path/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_text('original')
    local_registry=tmp_path/'platform/deployment/registry.json'
    local_registry.parent.mkdir(parents=True,exist_ok=True)
    local_registry.write_text(json.dumps({'migration_groups':[selected]}))
    with patch.object(host,'ROOT',tmp_path),patch.object(host,'load_manifests',return_value=[]):
        before=host.migration_fingerprint()
        for name in ('services/content-service/database-tools/owned_migration.py','services/content-service/migrations/versions/0005_owned_content.py'):
            source=tmp_path/name;source.write_text('changed')
            assert host.migration_fingerprint()!=before
            source.write_text('original')
