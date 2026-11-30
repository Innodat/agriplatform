"""Dedicated file routes keep ordinary API budgets and narrow credentialed CORS."""
import copy
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import pytest
import render_gateway as gateway

FILES={'pts':{'origin':'https://files.pts.stage.test','frontend_origin':'https://stage.test','cert':'/external/files.pem','key':'/external/files.key'}}

def manifest():
    value=copy.deepcopy(next(m for m in gateway.load_manifests() if m['id']=='pts'))
    value['private_files']={'session_paths':['/api/file-session','/api/file-session/clear','/api/file-contexts/*'],'read_paths':['/api/files/*']}
    return value

def test_dedicated_host_has_only_declared_methods_streaming_and_exact_frontend():
    routes=gateway.routes('api.stage.test','https://stage.test',[manifest()],file_origins=FILES)
    ordinary=next(r for r in routes if r['id']=='pts')
    assert ordinary['upstream']['timeout']=={'connect':5,'send':30,'read':30}
    session=next(r for r in routes if r['id']=='pts-file-session')
    read=next(r for r in routes if r['id']=='pts-file-read')
    assert session['host']==read['host']=='files.pts.stage.test'
    assert session['methods']==['POST','OPTIONS'] and read['methods']==['GET','HEAD','OPTIONS']
    assert read['uris']==['/api/files/*']
    assert read['plugins']['proxy-buffering']=={'disable_proxy_buffering':True}
    assert read['upstream']['timeout']=={'connect':5,'send':60,'read':30}
    assert session['plugins']['cors']['allow_origins']=='https://stage.test'
    assert session['plugins']['cors']['allow_credential'] is True
    assert 'proxy-cache' not in read['plugins']

@pytest.mark.parametrize('origin',['https://api.stage.test','https://foreign.test','http://files.pts.stage.test'])
def test_ambiguous_or_cross_site_file_host_is_rejected(origin):
    files=copy.deepcopy(FILES);files['pts']['origin']=origin
    with pytest.raises(ValueError):gateway.routes('api.stage.test','https://stage.test',[manifest()],file_origins=files)
