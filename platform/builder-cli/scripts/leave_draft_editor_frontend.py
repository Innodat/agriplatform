"""Build exact owner production assets once for actual public fixture configuration."""
import hashlib,json,os,subprocess,time
from pathlib import Path
import httpx

def production_frontends(targets,node,out,origins,apis,auth,anon_key,directory,register):
 manifests=[]
 for index,target in enumerate(targets):
  public=out/('public-'+str(index));config=out/('production-vite-'+str(index)+'.mjs')
  observer=Path(__file__).with_name('leave-draft-read-observer.mjs');observation=out/('context-controller-observation-'+str(index)+'.json');controller=target/'web/src/draft-controller.ts'
  plugin='import{instrumentDraftContextSource}from '+json.dumps(str(observer))+';import{createHash}from "node:crypto";import{writeFileSync}from "node:fs";const hash=value=>createHash("sha256").update(value).digest("hex");let hits=0;const observationPlugin={name:"leave-proof-current-context",enforce:"pre",transform(code,id){if(id!=='+json.dumps(str(controller))+')return null;if(++hits!==1)throw Error("duplicate_context_observation_module");const input=hash(code),output=instrumentDraftContextSource(code,input);writeFileSync('+json.dumps(str(observation))+',JSON.stringify({source_path:id,input_source_sha256:input,output_source_sha256:hash(output),transform_module_sha256:'+json.dumps(hashlib.sha256(observer.read_bytes()).hexdigest())+',transformed_sites:2,sites:["unchanged-client-call-dispatch-binding","current-validated-context-publication"],promise_signal_result:"unchanged; synchronous hooks catch exceptions",payload_emission:false,assets:"production-mode with disclosed proof instrumentation; not byte-identical release assets",overhead:"nonzero and unmeasured; synchronous observer work is included in browser latencies"},null,2)+"\\n",{mode:384});return{code:output,map:null};},buildEnd(error){if(!error&&hits!==1)throw Error("missing_context_observation_module");}};'
  config.write_text(plugin+'import base from '+json.dumps(str(target/'web/vite.config.ts'))+';import{mergeConfig}from '+json.dumps(str(target/'web/node_modules/vite/dist/node/index.js'))+';export default mergeConfig(await base({command:"build",mode:"production"}),{plugins:[observationPlugin],build:{outDir:'+json.dumps(str(public))+',emptyOutDir:true,sourcemap:false},preview:{host:"127.0.0.1",port:'+origins[index].rsplit(':',1)[1]+',strictPort:true,proxy:{"/api":{target:'+json.dumps(apis[index])+',rewrite:path=>path.slice(4)}}}});')
  env={'PATH':str(Path(node).parent)+':/usr/bin:/bin','VITE_LEAVE_AUTH_URL':auth,'VITE_LEAVE_AUTH_ANON_KEY':anon_key,'VITE_LEAVE_DIRECTORY_ORIGIN':directory}
  started=time.monotonic();command=[node,str(target/'web/node_modules/vite/bin/vite.js'),'build','--config',str(config)];built=subprocess.run(command,cwd=target/'web',env=env,capture_output=True,timeout=120);(out/('production-build-'+str(index)+'.log')).write_bytes(built.stdout+built.stderr);assert built.returncode==0,'production_frontend_build_failed'
  files=[p for p in sorted(public.rglob('*'))if p.is_file()];assert not any(p.suffix=='.map'for p in files),'public_source_map_file';assert not any(b'sourceMappingURL=data:'in p.read_bytes()for p in files if p.suffix=='.js'),'public_inline_source_map'
  witness=json.loads(observation.read_text());assert witness['input_source_sha256']==hashlib.sha256(controller.read_bytes()).hexdigest()and witness['transformed_sites']==2,'context_observation_source_mismatch'
  manifest=dict(owner=str(target),context_observation=witness,build_seconds=time.monotonic()-started,public_configuration=dict(auth_origin=auth,directory_origin=directory,business_api='same-origin /api proxy to actual Leave API'),sourcemap=False,public_map_files=0,inline_maps=False,assets=[dict(path=str(p.relative_to(public)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())for p in files]);manifests.append(manifest)
  log=(out/('production-preview-'+str(index)+'.log')).open('xb');process=subprocess.Popen([node,str(target/'web/node_modules/vite/bin/vite.js'),'preview','--config',str(config)],cwd=target/'web',env=env,stdout=log,stderr=log);register(process,log)
  with httpx.Client(timeout=1,trust_env=False)as client:
   for _ in range(100):
    try:
     if client.get(origins[index]+'/').status_code==200:break
    except httpx.HTTPError:pass
    time.sleep(.1)
   else:raise AssertionError('production_preview_not_ready')
 (out/'production-assets.json').write_text(json.dumps(manifests,indent=2)+'\n');return manifests
