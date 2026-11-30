"""Focused actual five-site HTTPS/context evidence; no authority or workload qualification."""
import argparse,asyncio,base64,contextlib,hashlib,importlib,json,os,ssl,subprocess,sys,tempfile,threading,time
from datetime import datetime,timezone
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
CASES={'leave-access':('apps/leave/api','access_client',False),'leave-people':('apps/leave/api','people_client',False),'people-access':('services/people','access_client',False),'access-session':('services/access','current_session_native',False),'access-live':('services/access','account_identity',True)}
ORG='11111111-1111-4111-8111-111111111111';PERSON='22222222-2222-4222-8222-222222222222';ACCOUNT='33333333-3333-4333-8333-333333333333';DRAFT='44444444-4444-4444-8444-444444444444'
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def properties(context):
 return dict(verify_mode=int(context.verify_mode),check_hostname=context.check_hostname,minimum_version=int(context.minimum_version),maximum_version=int(context.maximum_version),verify_flags=int(context.verify_flags),ca_sha256=hashlib.sha256(b''.join(sorted(context.get_ca_certs(binary_form=True)))).hexdigest(),ca_count=len(context.get_ca_certs()))
def keycert(out,name,san=None):
 key=out/(name+'.key');csr=out/(name+'.csr');cert=out/(name+'.pem')
 command=['openssl','req','-new','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-nodes','-keyout',str(key),'-subj','/CN='+name]
 if san:command+=['-out',str(csr),'-addext','subjectAltName=IP:'+san]
 else:command+=['-x509','-out',str(cert),'-days','2','-addext','basicConstraints=critical,CA:TRUE','-addext','keyUsage=critical,keyCertSign,cRLSign']
 subprocess.run(command,capture_output=True,check=True,timeout=10)
 if san:subprocess.run(['openssl','x509','-req','-in',str(csr),'-CA',str(out/'root.pem'),'-CAkey',str(out/'root.key'),'-CAcreateserial','-out',str(cert),'-days','2','-copy_extensions','copy'],capture_output=True,check=True,timeout=10)
 return cert,key
class Server:
 def __init__(self,folder,wrong=False):
  self.requests=[];self.mode='success';owner=self
  class Handler(BaseHTTPRequestHandler):
   protocol_version='HTTP/1.1'
   def log_message(self,*args):pass
   def do_POST(self):self.respond()
   def do_GET(self):self.respond()
   def respond(self):
    owner.requests.append(dict(authorization=self.headers.get('Authorization'),service_key=self.headers.get('X-Service-Key'),apikey=self.headers.get('apikey'),peer_port=self.client_address[1],method=self.command))
    length=int(self.headers.get('Content-Length',0));self.rfile.read(length)
    if owner.mode=='slow':time.sleep(.25)
    status=403 if owner.mode=='denied'else 302 if owner.mode=='redirect'else 200
    if status==403:value={'error_id':'access_denied','error':'safe','details':{}}
    else:value=owner.body
    body=json.dumps(value).encode();self.send_response(status)
    if status==302:self.send_header('Location',owner.origin+'/unexpected-redirect')
    self.send_header('Content-Length',str(len(body)));self.end_headers()
    try:self.wfile.write(body)
    except (OSError,ssl.SSLError):pass
  class HTTPServer(ThreadingHTTPServer):
   daemon_threads=True
   def handle_error(self,*args):pass
  self.server=HTTPServer(('127.0.0.1',0),Handler);context=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);name='wrong'if wrong else'good';context.load_cert_chain(folder/(name+'.pem'),folder/(name+'.key'));self.server.socket=context.wrap_socket(self.server.socket,server_side=True);self.origin='https://127.0.0.1:'+str(self.server.server_port);self.thread=threading.Thread(target=self.server.serve_forever,kwargs={'poll_interval':.02},daemon=True);self.thread.start()
 def close(self):self.server.shutdown();self.server.server_close();self.thread.join(timeout=2)
def jwt(issuer,index):
 encode=lambda value:base64.urlsafe_b64encode(json.dumps(value).encode()).rstrip(b'=').decode()
 return encode({'alg':'HS256','typ':'JWT'})+'.'+encode({'sub':ACCOUNT,'session_id':DRAFT,'iss':issuer,'aud':'authenticated','exp':int(time.time())+600,'iat':int(time.time())-1,'test_call':index})+'.c2lnbmF0dXJl'
def child(args):
 import httpx
 folder=Path(args.certificates);owner,module_name,trust=CASES[args.case];sys.path.insert(0,str(ROOT/owner));module=importlib.import_module(module_name);context=getattr(module,'_VERIFIED_TLS_CONTEXT',None);expected=httpx.create_ssl_context(verify=True,trust_env=trust)
 record=dict(case=args.case,source=str(ROOT/owner/(module_name+'.py')),source_sha256=digest(ROOT/owner/(module_name+'.py')),trust_env=trust,httpx_version=httpx.__version__,context_present=context is not None,default_properties=properties(context if context is not None else expected),expected_default=properties(expected))
 if args.environment_only:
  assert context is not None,'startup_context_missing';assert properties(context)==properties(expected),'startup_trust_configuration_changed'
 assert record['default_properties']==record['expected_default'],'default_verified_context_changed';assert expected.verify_mode==ssl.CERT_REQUIRED and expected.check_hostname
 server=Server(folder);wrong=Server(folder,True);factory_calls=0;original_factory=ssl.create_default_context;original_client=httpx.AsyncClient;constructed=[];closed=[];adapters={}
 class ObservedClient(original_client):
  def __init__(self,*a,**kw):super().__init__(*a,**kw);constructed.append(self)
  async def __aexit__(self,*a):
   try:return await super().__aexit__(*a)
   finally:closed.append(self)
 httpx.AsyncClient=ObservedClient
 if args.case=='leave-people':body=dict(status='found',org_id=ORG,person_id=PERSON,employment_id=DRAFT,revision='1',has_periods=True,observed_at='2026-11-08T00:00:00Z')
 elif args.case in ('access-session','access-live'):body=dict(id=ACCOUNT,email='synthetic@example.invalid',email_confirmed_at='2026-01-01T00:00:00Z')
 else:body={'observation':'current'}
 server.body=wrong.body=body
 class Budget:
  def __init__(self,seconds):self.deadline=time.monotonic()+seconds
  def remaining(self):return max(.001,self.deadline-time.monotonic())
 async def call(origin,index,seconds=2):
  authorization='Bearer '+(jwt(origin,index)if args.case=='access-session'else'test-'+str(index))
  if origin not in adapters:
   if args.case=='leave-access':adapters[origin]=module.AccessClient(origin,'test-owner','test-session','test-preference')
   elif args.case=='leave-people':adapters[origin]=module.PeopleClient(origin,'test-owner')
   elif args.case=='people-access':adapters[origin]=module.AccessClient(origin,'test-owner')
   elif args.case=='access-session':adapters[origin]=module.ProviderVerifier(origin,'test-public',origin,'authenticated')
  if args.case=='leave-access':return await adapters[origin].request('POST','/v2/check',authorization,Budget(seconds))
  if args.case=='leave-people':return await adapters[origin].read(authorization,ORG,PERSON,Budget(seconds))
  if args.case=='people-access':return await adapters[origin].post('/v2/check',{},time.monotonic()+seconds,authorization)
  if args.case=='access-session':return await adapters[origin](authorization[7:],time.monotonic()+seconds)
  return await module.live_account(authorization,time.monotonic()+seconds,{'SUPABASE_URL':origin,'SUPABASE_ANON_KEY':'test-public'})
 async def failed(origin,index,seconds=2,expected_status=503):
  try:await call(origin,index,seconds)
  except Exception as error:
   assert getattr(error,'status',None)==expected_status,('unexpected_failure_type',type(error).__name__)
  else:raise AssertionError('protected_transport_unexpectedly_succeeded')
 try:
  if args.environment_only:
   if trust:
    asyncio.run(call(server.origin,1));assert len(server.requests)==1;record['startup_configured_CA_trusted']=True
   else:
    asyncio.run(failed(server.origin,1));assert len(server.requests)==0;record['startup_environment_CA_ignored']=True
   return record
  asyncio.run(failed(server.origin,0));assert len(server.requests)==0,'untrusted_chain_forwarded_HTTP';record['untrusted_chain_rejected_before_HTTP']=True
  # Test CA is added only inside this isolated child; deployed CA contexts are never modified.
  if context is not None:context.load_verify_locations(cafile=str(folder/'root.pem'))
  def factory(*a,**kw):
   nonlocal factory_calls
   factory_calls+=1;value=original_factory(*a,**kw);value.load_verify_locations(cafile=str(folder/'root.pem'));return value
  ssl.create_default_context=factory
  first_constructed=len(constructed);first_closed=len(closed);asyncio.run(call(server.origin,1));asyncio.run(call(server.origin,2));positive_clients=constructed[first_constructed:];positive_closed=closed[first_closed:];assert len(positive_clients)==len(positive_closed)==2 and len({id(v)for v in positive_clients})==2 and set(positive_clients)==set(positive_closed)and all(v.is_closed for v in positive_clients),'fresh_clients_not_constructed_and_closed';record['positive_clients_constructed']=len(positive_clients);record['positive_clients_closed']=len(positive_closed);positive_requests=list(server.requests);record['repeated_request_context_constructions']=factory_calls;assert len(positive_requests)==2 and positive_requests[0]['authorization']!=positive_requests[1]['authorization'],'per_call_credentials_or_current_requests_lost';assert positive_requests[0]['peer_port']!=positive_requests[1]['peer_port'],'connection_unexpectedly_shared';record['fresh_clients_and_distinct_credentials']=True;record['distinct_connection_peer_ports']=True;record['server_protocol']='HTTP/1.1'
  asyncio.run(failed(wrong.origin,3));assert len(wrong.requests)==0,'hostname_mismatch_forwarded_HTTP';record['hostname_rejected_before_HTTP']=True
  server.mode='denied';asyncio.run(failed(server.origin,4,expected_status=401 if args.case.startswith('access-')else 403));assert len(server.requests)==3,'current_denial_was_cached';record['current_denial_observed']=True
  server.mode='redirect';asyncio.run(failed(server.origin,5));assert len(server.requests)==4,'redirect_followed';record['redirect_not_followed']=True
  server.mode='slow';started=time.monotonic();asyncio.run(failed(server.origin,6,seconds=.03));record['deadline_elapsed_ms']=(time.monotonic()-started)*1000;assert record['deadline_elapsed_ms']<500,'deadline_extended';record['deadline_preserved']=True
  if record['repeated_request_context_constructions']!=0:
   error=AssertionError('repeated_verified_CA_setup');error.evidence=record;raise error
  return record
 finally:httpx.AsyncClient=original_client;ssl.create_default_context=original_factory;wrong.close();server.close()
def main(args):
 if args.case:
  try:print(json.dumps(dict(status='passed',**child(args))))
  except Exception as error:print(json.dumps(dict(status='failed',case=args.case,failure_type=type(error).__name__,assertion=str(error)if isinstance(error,AssertionError)else None,evidence=getattr(error,'evidence',None))));sys.exit(1)
  return
 before={str(ROOT/owner/(module+'.py')):digest(ROOT/owner/(module+'.py'))for owner,module,_trust in CASES.values()};harness_before=digest(__file__);out=Path(args.output).resolve();out.mkdir(mode=0o700,parents=True,exist_ok=False);certs=out/'certificates';certs.mkdir(mode=0o700);keycert(certs,'root');keycert(certs,'good','127.0.0.1');keycert(certs,'wrong','127.0.0.2');store=certs/'root-store';store.mkdir();(store/'root.pem').write_bytes((certs/'root.pem').read_bytes());subprocess.run(['openssl','rehash',str(store)],capture_output=True,check=True,timeout=10);results=[]
 for case in CASES:
  for mode in ('default','file','directory'):
   environment_only=mode!='default'
   env={key:value for key,value in os.environ.items()if key not in ('SSL_CERT_FILE','SSL_CERT_DIR','HTTP_PROXY','HTTPS_PROXY','ALL_PROXY','http_proxy','https_proxy','all_proxy')};env['PYTHONDONTWRITEBYTECODE']='1'
   if mode=='file':env['SSL_CERT_FILE']=str(certs/'root.pem')
   if mode=='directory':env['SSL_CERT_DIR']=str(store)
   command=[sys.executable,__file__,'--case',case,'--certificates',str(certs),*(['--environment-only']if environment_only else[])];r=subprocess.run(command,capture_output=True,text=True,env=env,timeout=30);log=out/(case+'-'+mode+'.log');log.write_text(r.stdout+r.stderr);value=json.loads(r.stdout.strip().splitlines()[-1]);value['environment_mode']=mode;value['exit_code']=r.returncode;results.append(value)
 after={key:digest(key)for key in before};receipt=dict(status='passed'if all(v['status']=='passed'for v in results)and before==after and harness_before==digest(__file__)else'failed',source_before=before,source_after=after,harness_sha256=harness_before,scope='isolated actual five-site TLS/HTTP behavior, no current authority/database or workload qualification',python=sys.version,results=results);(out/'result.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(status=receipt['status'],result=str(out/'result.json'))));sys.exit(receipt['status']!='passed')
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('--output');parser.add_argument('--case',choices=CASES);parser.add_argument('--certificates');parser.add_argument('--environment-only',action='store_true');main(parser.parse_args())
