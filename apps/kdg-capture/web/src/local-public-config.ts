import {validateKdgEmailAuthConfig} from './auth-public-input.js';
export type KdgLocalPublicConfig=Readonly<{org:string;url:string;publicKey:string;codeLength?:number;emailRedirectTo?:string}>;
export const KDG_PRODUCTION_ORIGIN='https://kdg.machon.io';
const productionAuthOrigin='https://gjbsnxmbhxsvcblzgfts.supabase.co';
const publicFields=['schema_version','environment_kind','org_id','auth_url','auth_public_key'];
const loopback=(url:URL)=>['http:','https:'].includes(url.protocol)&&['localhost','127.0.0.1','[::1]'].includes(url.hostname);
function privateDeviceOrigin(url:URL):boolean{
 const octets=url.hostname.split('.');
 if(url.protocol!=='https:'||url.port!=='8443'||octets.length!==4||!octets.every(part=>/^\d{1,3}$/.test(part)&&Number(part)<=255))return false;
 const [first,second]=octets.map(Number);
 return first===10||(first===172&&second>=16&&second<=31)||(first===192&&second===168);
}
function productionKey(key:string):boolean{
 const secret=/sb_secret_[A-Za-z0-9_-]+/;
 if(key.trim()!==key||secret.test(key))return false;
 if(key.startsWith('sb_publishable_'))return true;
 const parts=key.split('.');
 if(parts.length!==3||!parts.every(part=>/^[A-Za-z0-9_-]+$/.test(part)))return false;
 const decoded=parts.map(part=>atob(part.replace(/-/g,'+').replace(/_/g,'/')));
 if(decoded.some((part,index)=>secret.test(part)||btoa(part).replace(/=+$/,'').replace(/\+/g,'-').replace(/\//g,'_')!==parts[index]))return false;
 const [header,payload,signature]=decoded;
 if(signature.length!==32)return false;
 const utf8=new TextDecoder('utf-8',{fatal:true});
 const json=(value:string)=>JSON.parse(utf8.decode(Uint8Array.from(value,char=>char.charCodeAt(0))));
 const metadata=json(header),claims=json(payload);
 return metadata?.alg==='HS256'&&(metadata.typ===undefined||metadata.typ==='JWT')&&
  claims?.role==='anon'&&!secret.test(JSON.stringify(metadata))&&!secret.test(JSON.stringify(claims));
}
/** Select the closed public profile for the page's current origin. */
export function parseKdgLocalPublicConfig(input:unknown,pageOrigin:string):KdgLocalPublicConfig|null{
 try{
  const page=new URL(pageOrigin);if(page.origin!==pageOrigin)return null;
  if(!input||typeof input!=='object'||Array.isArray(input))return null;
  const value=input as Record<string,unknown>;
  const fields=value.environment_kind==='production'?[...publicFields,'app_origin']:publicFields;
  if(Object.keys(value).length!==fields.length||!fields.every(field=>Object.hasOwn(value,field)))return null;
  if(value.schema_version!==1)return null;
  if(typeof value.org_id!=='string'||value.org_id.trim()!==value.org_id||!/^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/.test(value.org_id)||value.org_id==='00000000-0000-0000-0000-000000000000')return null;
  if(typeof value.auth_url!=='string'||typeof value.auth_public_key!=='string')return null;
  if(value.environment_kind==='production'){
   if(pageOrigin!==KDG_PRODUCTION_ORIGIN||value.app_origin!==pageOrigin||value.auth_url!==productionAuthOrigin||!productionKey(value.auth_public_key))return null;
  }else if(value.environment_kind==='device_disposable'){
   if(!privateDeviceOrigin(page)||value.auth_url!==pageOrigin)return null;
  }else if((value.environment_kind!=='local_disposable'&&value.environment_kind!=='ci_disposable')||!loopback(page)||!loopback(new URL(value.auth_url)))return null;
  validateKdgEmailAuthConfig({url:value.auth_url,publicKey:value.auth_public_key});
  const config={org:value.org_id,url:value.auth_url,publicKey:value.auth_public_key};
  return Object.freeze(value.environment_kind==='production'
   ?{...config,codeLength:8,emailRedirectTo:KDG_PRODUCTION_ORIGIN+'/'}
   :config);
 }catch{return null;}
}
