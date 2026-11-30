"""Render standalone APISIX YAML (JSON is a YAML subset) and Compose externally."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
from urllib.parse import urlsplit
from release import ROOT, load_manifests
from content_policy import validate_policy,environment as content_environment
from tls.renew import KDG_HOST, atomic
APISIX='apache/apisix:3.18.0-debian@sha256:84e6b5e787e9f889ebff88161cb9a16599bafcffa236c6b54c7f779a0655940d'
KDG_INGRESS = 'kdg_ingress'
KDG_NETWORK = {'name': 'kdg-production-ingress', 'external': True}
KDG_ROUTE_IDS = {'kdg-api', 'kdg-web'}
KDG_SHELL_FILES = {'index.html', 'sw.js', 'manifest.webmanifest', 'icon.svg'}


def kdg_routes():
    source = ROOT / 'apps/kdg-capture/deployment/gateway_routes.py'
    spec = importlib.util.spec_from_file_location('kdg_gateway_routes', source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.routes()


def kdg_route(route):
    hosts = [route.get('host'), *route.get('hosts', [])]
    return route.get('id') in KDG_ROUTE_IDS or any(
        isinstance(host, str) and host.lower() == KDG_HOST for host in hosts)


def kdg_sni(certificate):
    return certificate.get('id') == 'kdg' or any(name.lower() == KDG_HOST for name in certificate.get('snis', []))


def valid_kdg_certificate(certificate):
    return (isinstance(certificate, dict) and set(certificate) == {'id', 'snis', 'cert', 'key'}
            and certificate['id'] == 'kdg' and certificate['snis'] == [KDG_HOST]
            and all(isinstance(certificate[field], str) and certificate[field] for field in ('cert', 'key')))


def add_kdg_gateway(document, compose, certificate):
    if (compose['name'] != 'agriplatform-production' or not valid_kdg_certificate(certificate)
            or KDG_ROUTE_IDS.intersection(compose['services'])
            or KDG_INGRESS in compose['networks'] or 'networks' in compose['services']['gateway']
            or any(kdg_route(route) for route in document['routes'])
            or any(kdg_sni(entry) for entry in document['ssls'])):
        raise ValueError('kdg_gateway_projection_invalid')
    document['routes'].extend(kdg_routes())
    document['ssls'].append(certificate)
    compose['networks'][KDG_INGRESS] = KDG_NETWORK.copy()
    compose['services']['gateway']['networks'] = ['default', KDG_INGRESS]


def valid_kdg_frontend(artifacts):
    if not isinstance(artifacts, list) or not 1 <= len(artifacts) <= 256:
        return False
    names = set()
    size = 0
    for artifact in artifacts:
        if not isinstance(artifact, dict) or set(artifact) != {'path', 'bytes', 'sha256'}:
            return False
        name, length, digest = artifact['path'], artifact['bytes'], artifact['sha256']
        if (not isinstance(name, str) or name in names
                or (name not in KDG_SHELL_FILES and not re.fullmatch(r'assets/[A-Za-z0-9_-]+\.(?:js|css)', name))
                or type(length) is not int or not 0 <= length <= 8 * 1024 * 1024
                or not isinstance(digest, str) or not re.fullmatch('[a-f0-9]{64}', digest)):
            return False
        names.add(name)
        size += length
    return (size <= 32 * 1024 * 1024 and KDG_SHELL_FILES <= names
            and any(name.startswith('assets/') and name.endswith('.js') for name in names))


def retained_kdg_certificate(previous, environment):
    if previous is None:
        return None
    marked = 'kdg_frontend' in previous
    if environment != 'production':
        if marked:
            raise ValueError('kdg_gateway_predecessor_invalid')
        return None
    try:
        compose_path = Path(previous['compose'])
        compose = json.loads(compose_path.read_text())
        routes_path = compose_path.with_name('apisix.yaml')
        document = json.loads(routes_path.read_text().removesuffix('\n#END\n'))
        services = compose['services']
        gateway = services['gateway']
        routes = [route for route in document['routes'] if kdg_route(route)]
        certificates = [entry for entry in document['ssls'] if kdg_sni(entry)]
        attached = [name for name, service in services.items() if KDG_INGRESS in service.get('networks', ())]
        networks = compose['networks']
        if not (marked or routes or certificates or attached or KDG_INGRESS in networks
                or KDG_ROUTE_IDS.intersection(services)):
            return None
        if (not valid_kdg_frontend(previous['kdg_frontend'])
                or compose['name'] != 'agriplatform-production' or not compose_path.is_absolute()
                or attached != ['gateway'] or KDG_ROUTE_IDS.intersection(services)
                or gateway['networks'] != ['default', KDG_INGRESS] or networks[KDG_INGRESS] != KDG_NETWORK
                or str(routes_path) + ':/usr/local/apisix/conf/apisix.yaml:ro' not in gateway['volumes']
                or routes != kdg_routes() or len(certificates) != 1
                or not valid_kdg_certificate(certificates[0])):
            raise ValueError
        return certificates[0]
    except (AttributeError, KeyError, OSError, TypeError, ValueError):
        raise ValueError('kdg_gateway_predecessor_invalid') from None

def require_compose():
 version=subprocess.check_output(['docker','compose','version','--short'],text=True,timeout=10).strip().lstrip('v')
 match=re.match(r'(\d+)\.(\d+)\.(\d+)',version)
 if not match or tuple(map(int,match.groups()))<(2,30,0):raise ValueError('Docker Compose >=2.30.0 required for literal raw env files')
 return version

def origin(value):
 u=urlsplit(value)
 if u.scheme!='https' or not u.hostname or u.username or u.password or u.path != '' or u.query or u.fragment:raise ValueError('HTTPS origin required')
 return u

def file_configuration(host,site,manifests,file_origins):
 if not isinstance(file_origins,dict):raise ValueError('invalid private file origins')
 known={m['id'] for m in manifests if 'private_files' in m};seen={host};result={}
 if set(file_origins)-known:raise ValueError('undeclared private file owner')
 web=origin(site)
 for app,value in file_origins.items():
  if not isinstance(value,dict) or set(value)!={'origin','frontend_origin','cert','key'}:raise ValueError('invalid private file origin input')
  file=origin(value['origin'])
  if value['frontend_origin']!=site or not file.hostname.endswith('.'+web.hostname) or file.port!=web.port or file.hostname in seen:raise ValueError('dedicated same-site file origin required')
  if any(not Path(value[name]).is_absolute() for name in ('cert','key')):raise ValueError('absolute file certificate input required')
  seen.add(file.hostname);result[app]=value
 return result

def routes(host='api.scribeswell.com',site='https://scribeswell.com',manifests=None,*,file_origins=None):
 manifests=load_manifests() if manifests is None else manifests
 selected=file_configuration(host,site,manifests,file_origins or {})
 result=[]
 for m in manifests:
  if 'public' not in m:continue
  prefix=m['public']['prefix']
  result.append({'id':m['id'],'host':host,'uris':[prefix+p for p in m['public']['paths']], 'methods':m['public']['methods'],'vars':[['scheme','==','https']], 'plugins':{'proxy-rewrite':{'regex_uri':['^'+prefix+m['public'].get('native_mount','')+'/(.*)','/$1']},'cors':{'allow_origins':('https://leave.machon.io' if m['id']=='leave' else site+',https://leave.machon.io' if m['id']=='directory' and any(item['id']=='leave' for item in manifests) else site),'allow_methods':','.join(m['public']['methods']),'allow_headers':'Authorization,Content-Type,X-Org-ID','allow_credential':True,'max_age':600}},'upstream':{'type':'roundrobin','nodes':{m['id']+':8000':1},'timeout':{'connect':5,'send':30,'read':30}}})
  if m['id']=='pts':
   # The app reauthorizes conditional JSON reads before returning any 304.
   result[-1]['plugins']['cors'].update(allow_headers='Authorization,Content-Type,X-Org-ID,If-None-Match',expose_headers='ETag')
  if m['id'] in selected:
   config=selected[m['id']]
   for name,paths,methods in [('session',m['private_files']['session_paths'],['POST','OPTIONS']),('read',m['private_files']['read_paths'],['GET','HEAD','OPTIONS'])]:
    result.append({'id':m['id']+'-file-'+name,'host':origin(config['origin']).hostname,'uris':paths,'methods':methods,'vars':[['scheme','==','https']],
     'plugins':{'cors':{'allow_origins':config['frontend_origin'],'allow_methods':','.join(methods),'allow_headers':'Authorization,Content-Type,Range,If-Range','allow_credential':True,'max_age':600},
      'proxy-buffering':{'disable_proxy_buffering':True},'response-rewrite':{'headers':{'set':{'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'}}}},
     'upstream':{'type':'roundrobin','nodes':{m['id']+':8000':1},'timeout':{'connect':5,'send':60,'read':30}}})
 return result

def render(output,env_dir,images,site,api,cert,key,environment,*,file_origins=None,kdg_certificate=None):
 origin(site);host=origin(api).hostname
 if environment not in ('staging','production'):raise ValueError('invalid environment')
 if environment=='staging' and (site=='https://scribeswell.com' or host=='api.scribeswell.com'):raise ValueError('production staging target rejected')
 if not output.is_absolute() or not env_dir.is_absolute() or output.resolve().is_relative_to(ROOT) or env_dir.resolve().is_relative_to(ROOT):raise ValueError('external absolute paths outside repository required')
 subprocess.run(['openssl','verify','-trusted',str(cert),'-partial_chain','-no-CAfile','-no-CApath','-no-CAstore','-verify_hostname',host,str(cert)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
 subprocess.run(['openssl','x509','-in',str(cert),'-noout','-checkend','86400'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
 pubcert=subprocess.check_output(['openssl','x509','-in',str(cert),'-pubkey','-noout'],timeout=10,stderr=subprocess.DEVNULL)
 pubkey=subprocess.check_output(['openssl','pkey','-in',str(key),'-passin','pass:','-pubout'],stderr=subprocess.DEVNULL,timeout=10)
 if pubcert!=pubkey:raise ValueError('certificate key mismatch')
 manifests=load_manifests();services={}
 selected=file_configuration(host,site,manifests,file_origins or {})
 if {m['id'] for m in manifests if 'private_files' in m}!=set(selected):raise ValueError('missing private file origin')
 file_certificates=[]
 for app,value in selected.items():
  file_host=origin(value['origin']).hostname;file_cert=Path(value['cert']);file_key=Path(value['key'])
  subprocess.run(['openssl','verify','-trusted',str(file_cert),'-partial_chain','-no-CAfile','-no-CApath','-no-CAstore','-verify_hostname',file_host,str(file_cert)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
  subprocess.run(['openssl','x509','-in',str(file_cert),'-noout','-checkend','86400'],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10)
  if subprocess.check_output(['openssl','x509','-in',str(file_cert),'-pubkey','-noout'],timeout=10,stderr=subprocess.DEVNULL)!=subprocess.check_output(['openssl','pkey','-in',str(file_key),'-passin','pass:','-pubout'],timeout=10,stderr=subprocess.DEVNULL):raise ValueError('file certificate key mismatch')
  file_certificates.append({'id':app+'-files','snis':[file_host],'cert':file_cert.read_text(),'key':file_key.read_text()})
 for m in manifests:
  image=images.get(m['id'],'')
  if not re.fullmatch(r'[a-zA-Z0-9./:_-]+@sha256:[0-9a-f]{64}',image):raise ValueError('immutable image digest required')
  if not (env_dir/m['env_file']).is_file():raise ValueError('missing runtime environment file')
  services[m['id']]={'image':image,'env_file':[{'path':str(env_dir/m['env_file']),'format':'raw'}],'restart':'unless-stopped','read_only':True,'tmpfs':['/tmp'],'cap_drop':['ALL'],'security_opt':['no-new-privileges:true'],'stop_grace_period':'30s','logging':{'driver':'json-file','options':{'max-size':'10m','max-file':'3'}}}
  if m['id']=='content':services[m['id']]['volumes']=[validate_policy(env_dir,content_environment(env_dir))]
  services[m['id']]['healthcheck']={'test':['CMD','python','-c',"import urllib.request; urllib.request.urlopen("+repr('http://127.0.0.1:8000'+m['health_path'])+", timeout=3)"],'interval':'15s','timeout':'5s','start_period':'20s','retries':4}
  if m['depends_on']:services[m['id']]['depends_on']={d:{'condition':'service_healthy'} for d in m['depends_on']}
 config={'apisix':{'node_listen':9080,'enable_admin':False,'enable_control':False,'ssl':{'enable':True,'listen':[{'port':9443}]}},'deployment':{'role':'data_plane','role_data_plane':{'config_provider':'yaml'}},'nginx_config':{'error_log':'/dev/null','http':{'enable_access_log':True,'access_log':'/dev/stdout','access_log_format':'{"service":"gateway","status":$status,"duration":$request_time,"request_id":"$request_id"}','access_log_format_escape':'json'}}}
 if selected:config['nginx_config']['http']['send_timeout']='60s'
 # Error logs are disabled at gateway: nginx upstream diagnostics include raw query URLs.
 document={'routes':routes(host,site,manifests,file_origins=selected),'ssls':[{'id':'api','snis':[host],'cert':cert.read_text(),'key':key.read_text()},*file_certificates]}
 secret=output/'apisix.yaml'
 services['gateway']={'image':APISIX,'restart':'unless-stopped','ports':['443:9443'],'volumes':[str(output/'config.yaml')+':/usr/local/apisix/conf/config.yaml:ro',str(secret)+':/usr/local/apisix/conf/apisix.yaml:ro'],'stop_grace_period':'30s','logging':{'driver':'json-file','options':{'max-size':'10m','max-file':'3'}},'depends_on':{m['id']:{'condition':'service_healthy'} for m in manifests if 'public' in m}}
 compose={'name':'agriplatform-'+environment,'services':services,'networks':{'default':{'enable_ipv6':True}}}
 if kdg_certificate is not None:add_kdg_gateway(document,compose,kdg_certificate)
 output.mkdir(parents=True,exist_ok=True,mode=0o750)
 (output/'config.yaml').write_text(json.dumps(config,indent=2)+'\n')
 atomic(secret,(json.dumps(document,indent=2)+'\n#END\n').encode(),0o640)
 (output/'compose.json').write_text(json.dumps(compose,indent=2)+'\n')
 return services

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--env-dir',type=Path,required=True);p.add_argument('--images',type=Path,required=True);p.add_argument('--site',required=True);p.add_argument('--api',required=True);p.add_argument('--cert',type=Path,required=True);p.add_argument('--key',type=Path,required=True);p.add_argument('--environment',choices=['staging','production'],required=True);p.add_argument('--file-origins',type=Path);a=p.parse_args()
 try:
  require_compose()
  render(a.output,a.env_dir,json.loads(a.images.read_text()),a.site,a.api,a.cert,a.key,a.environment,file_origins=json.loads(a.file_origins.read_text()) if a.file_origins else None)
 except Exception:raise SystemExit('Gateway rendering failed; verify inputs and certificate without logging secret contents') from None
