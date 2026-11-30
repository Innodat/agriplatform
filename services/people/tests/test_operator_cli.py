"""Untrusted flags/targets do not confer authority or expose input in diagnostics."""
import json,subprocess,sys,os
from pathlib import Path
import pytest
OWNER=Path(__file__).resolve().parents[1]
SENTINEL='PRIVATE_COMMAND_CREDENTIAL_SENTINEL'
@pytest.mark.parametrize('args',[
 ['execute','--target','missing','--actor-id',SENTINEL],
 ['execute','--target','missing','--command-file',SENTINEL],
 ['outcome','--target','missing','--target',SENTINEL],
])
def test_untrusted_cli_input_has_only_safe_code(args):
    result=subprocess.run([sys.executable,str(OWNER/'operator_cli.py'),*args],capture_output=True,text=True,env={'PATH':'/usr/bin:/bin','LC_ALL':'C.UTF-8'})
    assert result.returncode==2 and SENTINEL not in result.stdout+result.stderr and 'Traceback' not in result.stdout+result.stderr
    assert json.loads(result.stdout)['code'] in ('command_invalid','people_operator_target_invalid')

def test_runtime_target_cannot_select_owner_or_bypass_private_permissions(tmp_path):
    target=tmp_path/'runtime.json';target.write_text(json.dumps({'database_url':SENTINEL}));target.chmod(0o644)
    result=subprocess.run([sys.executable,str(OWNER/'operator_cli.py'),'execute','--target',str(target)],capture_output=True,text=True)
    assert result.returncode==2 and json.loads(result.stdout)=={'code':'people_operator_target_invalid'} and SENTINEL not in result.stdout+result.stderr
