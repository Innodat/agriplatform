"""Head29/head30 keep historical source authority; mutate copies only."""
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

OWNER=Path(__file__).resolve().parents[1]

@pytest.fixture
def copied_owner(tmp_path):
    destination=tmp_path/'services/access/identity-migrations'
    shutil.copytree(OWNER/'identity-migrations',destination,ignore=shutil.ignore_patterns('__pycache__'))
    return destination


def verify_head(path, head):
    # Source verification is isolated from native catalog/role I/O here. Actual
    # native grant/routine behavior is proved by the guarded owner qualifier.
    driver='''import sys,json
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import identity_baseline as b
import identity_session_catalog as current
import identity_cleanup_catalog as cleanup
head=int(sys.argv[2])
b.verify_owned_history=lambda connection:b.FILE_CLEANUP_REVISION if head==30 else b.CURRENT_SESSION_REVISION
b.verify_legacy_history=lambda connection:None
current.verify_session_roles=lambda connection:None
cleanup.verify_cleanup_roles=lambda connection:None
# Only native catalogue I/O is replaced: head30 has intentional additive objects.
# The real cleanup validator still checks every inherited source/reference pin.
current.reference_document=lambda connection:json.loads((current.HERE/('file-cleanup-reference.json' if head==30 else 'current-session-reference.json')).read_text())
#29 remains a supported predecessor, while0030 is now the activation head.
try:b.verify_owned_postcondition(object(),require_head=head==30)
except b.BaselineError as error:print(str(error));raise SystemExit(7)
print('head'+str(head)+'_verified')
'''
    return subprocess.run([sys.executable,'-I','-B','-c',driver,str(path),str(head)],capture_output=True,text=True,timeout=15)


@pytest.mark.parametrize('head',[29,30])
def test_unchanged_copied_owner_accepts_supported_head(copied_owner,head):
    result=verify_head(copied_owner,head)
    assert result.returncode==0,result.stdout+result.stderr
    assert result.stdout.strip()==f'head{head}_verified'


@pytest.mark.parametrize('migration',[
    '0002_actor_registry.py','0018_account_actor_ensure.py','0021_studies_account_setup.py',
    '0023_language_preferences.py','0024_account_grant_target.py','0025_capability_reader.py',
    '0026_discovery.py','0027_people_setup_references.py','0028_actor_displays.py'])
@pytest.mark.parametrize('head',[29,30])
def test_changed_historical_migration_cannot_pass_supported_head(copied_owner,migration,head):
    path=copied_owner/'versions'/migration
    path.write_text(path.read_text()+'\n# copied-source mutation\n')
    result=verify_head(copied_owner,head)
    assert result.returncode==7,result.stdout+result.stderr
    assert 'unavailable' in result.stdout


@pytest.mark.parametrize('source',[
    'versions/0029_current_session.py','account-grant-target-reference.json',
    'capability-reader-reference.json','discovery-reference.json',
    'people-setup-reference.json','actor-display-reference.json',
    'current-session-reference.json'])
def test_changed_inherited_source_cannot_pass_head30(copied_owner,source):
    path=copied_owner/source
    path.write_text(path.read_text()+'\n')
    result=verify_head(copied_owner,30)
    assert result.returncode==7,result.stdout+result.stderr
    assert result.stdout.strip()=='identity_file_cleanup_predecessor_unavailable'
