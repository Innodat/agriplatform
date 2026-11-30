/** Build the same public shell from an explicit production or disposable profile. */
import {closeSync,constants,fstatSync,openSync,readSync,realpathSync} from 'node:fs';
import {isAbsolute,resolve,sep} from 'node:path';
import {fileURLToPath} from 'node:url';
import {defineConfig} from 'vite';
import react from '@vitejs/plugin-react';
import {KDG_PRODUCTION_ORIGIN,parseKdgLocalPublicConfig} from './src/local-public-config.ts';
import {ownShellBuild} from './scripts/own-shell-build.mjs';
const web=fileURLToPath(new URL('.',import.meta.url));
function readBuildInput(path:string|undefined):Record<string,unknown>{
 if(!path||!isAbsolute(path))throw Error();
 const actual=realpathSync(path);
 if([resolve(path),actual].some(value=>value.startsWith(resolve(web,'..')+sep)||value.split(sep).includes('node_modules')))throw Error();
 const file=openSync(actual,constants.O_RDONLY|constants.O_NONBLOCK|constants.O_NOFOLLOW);
 try{
  const stat=fstatSync(file),buffer=Buffer.alloc(8193);
  if(!stat.isFile()||stat.size>=buffer.length)throw Error();
  let size=0;
  while(size<buffer.length){
   const read=readSync(file,buffer,size,buffer.length-size,null);
   if(read===0)break;
   size+=read;
  }
  if(size===buffer.length)throw Error();
  const input=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(buffer.subarray(0,size)));
  if(!input||typeof input!=='object'||Array.isArray(input))throw Error();
  return input;
 }finally{closeSync(file);}
}

function disposablePublicInput(input:Record<string,unknown>):Record<string,unknown>{
 const {api_origin,...config}=input;
 if(typeof api_origin!=='string')throw Error();
 const target=new URL(api_origin);
 const pageOrigin=config.environment_kind==='device_disposable'?config.auth_url:'http://127.0.0.1:5177';
 if(target.origin!==api_origin||target.protocol!=='http:'||target.hostname!=='127.0.0.1'||!target.port||Number(target.port)===0||typeof pageOrigin!=='string'||!parseKdgLocalPublicConfig(config,pageOrigin))throw Error();
 return config;
}

export default defineConfig(({command,mode})=>{
 try{
  const production=mode==='kdg-production';
  const otherInput=production?'KDG_LOCAL_WEB_CONFIG':'KDG_PRODUCTION_WEB_CONFIG';
  if(Object.hasOwn(process.env,otherInput)||(production&&command!=='build'))throw Error();
  const input=readBuildInput(production?process.env.KDG_PRODUCTION_WEB_CONFIG:process.env.KDG_LOCAL_WEB_CONFIG);
  const config=production?input:disposablePublicInput(input);
  const releaseAuth=production?parseKdgLocalPublicConfig(config,KDG_PRODUCTION_ORIGIN):null;
  if(production&&!releaseAuth)throw Error();
  const json=JSON.stringify(config).replaceAll('<','\\u003c').replaceAll('\u2028','\\u2028').replaceAll('\u2029','\\u2029');
  return {
   root:web,base:'/',envDir:false,envPrefix:[],publicDir:false,tsconfig:resolve(web,'tsconfig.auth.json'),
   plugins:[
    react(),
    {
     name:'kdg-explicit-public-build-config',
     transformIndexHtml(html){
      const pattern=/<script id="kdg-local-config" type="application\/json">[\s\S]*?<\/script>/g;
      if([...html.matchAll(pattern)].length!==1)throw Error('kdg_shell_configuration_invalid');
      return html.replace(pattern,()=>'<script id="kdg-local-config" type="application/json">'+json+'</script>');
     },
     transform(code,id){
      // The SDK accepts an explicit URL. Keep its bundled default on the same approved Auth project.
      if(releaseAuth&&id.includes('/@supabase/auth-js/')&&code.includes('http://localhost:9999')){
       return code.replaceAll('http://localhost:9999',releaseAuth.url+'/auth/v1');
      }
     },
    },
    ownShellBuild(),
   ],
   build:{emptyOutDir:false},
  };
 }catch{throw Error('kdg_shell_configuration_invalid');}
});
