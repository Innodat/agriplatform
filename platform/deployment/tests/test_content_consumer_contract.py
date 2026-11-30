"""Content activation must not silently break the current legacy PtS reader."""
import copy
from unittest.mock import patch
import pytest
import test_host

host=test_host.host

@pytest.mark.parametrize('contract',[None,'signed-read-v1','unknown',True])
def test_current_or_unknown_pts_contract_blocks_before_any_release_effect(tmp_path,contract):
    harness=test_host.Host();config,public,manifests=harness.setup_target(tmp_path)
    current=host.load_manifests()
    pts=next(item for item in current if item['id']=='pts')
    assert pts.pop('content_read_contract')=='owned-private-stream-v2'
    if contract is not None:pts['content_read_contract']=contract
    with patch.object(host,'load_manifests',return_value=current),patch.object(host,'execute') as execute,patch.object(host,'render') as render,patch.object(host,'require_compose') as compose:
        with pytest.raises(ValueError,match='content_consumer_contract_incompatible'):
            host.deploy('staging','a'*40,tmp_path/'images.json',tmp_path/'config.json',tmp_path/'attempt',tmp_path/'public.json')
    execute.assert_not_called();render.assert_not_called();compose.assert_not_called()
    assert not (tmp_path/'state').exists()

def test_synthetic_compatible_declaration_reaches_policy_and_migration_guards(tmp_path):
    harness=test_host.Host();config,public,manifests=harness.setup_target(tmp_path)
    compatible=copy.deepcopy(manifests)
    next(item for item in compatible if item['id']=='pts')['content_read_contract']='owned-private-stream-v2'
    with patch.object(host,'validate_content_policy',side_effect=ValueError('policy_guard_reached')):
        with pytest.raises(ValueError,match='policy_guard_reached'):host.preflight(config,'staging',compatible,public)
    path=tmp_path/'env/pts-migrations.env'
    path.write_text(path.read_text().replace('content_migrator:','postgres:'))
    with pytest.raises(ValueError,match='database project/role mismatch'):host.preflight(config,'staging',compatible,public)
