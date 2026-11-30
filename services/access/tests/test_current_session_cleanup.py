"""Failure cleanup owns both containers and refuses changed API custody."""
from copy import deepcopy
import json
from pathlib import Path
import sys
from types import SimpleNamespace

import pytest

sys.path.insert(0,str(Path(__file__).resolve().parent))
import qualify_current_session as q

@pytest.fixture
def fixture(tmp_path,monkeypatch):
    monkeypatch.setattr(q,'ROOT',tmp_path)
    monkeypatch.setattr(q,'guard',lambda:({},tmp_path))
    import dev,native_cli
    monkeypatch.setattr(dev,'project_identity',lambda *args:'project')
    monkeypatch.setattr(native_cli,'network',lambda *args:'network-id')
    directory=tmp_path/'platform/deployment/.local/e1-current-session/failed'
    directory.mkdir(parents=True)
    nonce='1'*32
    frame={'nonce':nonce,'container':'e1-current-session-'+nonce[:16],'container_id':'provider-id','port':'54321',
           'packaged_container':'e1-current-session-api-'+nonce[:16],'packaged_container_id':'api-id','packaged_image_id':'sha256:synthetic-api'}
    q.private(directory/'private.json',{key:value for key,value in frame.items() if not key.startswith('packaged_')})
    q.private(directory/'packaged-private.json',frame)
    common={'Mounts':[],'HostConfig':{'RestartPolicy':{'Name':'no'},'LogConfig':{'Type':'none'}},'State':{'Running':True,'ExitCode':0,'OOMKilled':False}}
    provider={**deepcopy(common),'Id':'provider-id','Image':q.IMAGE_ID,'Config':{'Image':q.IMAGE,'Labels':{'agriplatform.current-session':nonce,'agriplatform.run':q.RUN}},
              'NetworkSettings':{'Networks':{'project-network':{'NetworkID':'network-id'}},'Ports':{'9999/tcp':[{'HostIp':'127.0.0.1','HostPort':'54321'}]}}}
    api={**deepcopy(common),'Id':'api-id','Image':frame['packaged_image_id'],'Config':{'Image':frame['packaged_image_id'],'Labels':{'agriplatform.current-session-api':nonce,'agriplatform.run':q.RUN}}}
    api['HostConfig']['NetworkMode']='container:provider-id'
    states={frame['container']:provider,frame['packaged_container']:api};stops=[]
    def command(argv,*args,**kwargs):
        name=argv[-1]
        if argv[1]=='inspect':return SimpleNamespace(stdout=json.dumps([states[name]]).encode())
        assert argv[1]=='stop'
        stops.append(name);states[name]['State']['Running']=False
        return SimpleNamespace(stdout=b'')
    monkeypatch.setattr(q,'command',command)
    return directory,frame,api,stops


def test_failed_packaged_frame_stops_and_retains_both_outcomes(fixture):
    directory,frame,api,stops=fixture
    q.cleanup_failed(directory)
    assert stops==[frame['packaged_container'],frame['container']]
    outcomes=json.loads(next(directory.glob('failed-fixture-shutdown-*.json')).read_text())
    assert set(outcomes)=={'provider','packaged_api'}
    for outcome in outcomes.values():
        assert outcome['was_running'] and not outcome['running'] and not outcome['forced']
        assert outcome['failed_container_and_clone_retained']


@pytest.mark.parametrize('field',['id','image','configured_image','label','run','network','mount','restart','log'])
def test_changed_packaged_custody_stops_neither_container(fixture,field):
    directory,frame,api,stops=fixture
    if field=='id':api['Id']='foreign'
    elif field=='image':api['Image']='sha256:foreign'
    elif field=='configured_image':api['Config']['Image']='sha256:foreign'
    elif field=='label':api['Config']['Labels']['agriplatform.current-session-api']='foreign'
    elif field=='run':api['Config']['Labels']['agriplatform.run']='foreign'
    elif field=='network':api['HostConfig']['NetworkMode']='bridge'
    elif field=='mount':api['Mounts']=[{'Source':'foreign'}]
    elif field=='restart':api['HostConfig']['RestartPolicy']['Name']='always'
    else:api['HostConfig']['LogConfig']['Type']='json-file'
    with pytest.raises(AssertionError,match='cleanup_packaged_'):
        q.cleanup_failed(directory)
    assert stops==[]
