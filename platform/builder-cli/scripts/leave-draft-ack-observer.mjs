/** Test-only witness for the source-bound controller's accepted frozen snapshot clone.
 * Registry contents stay in memory; only operation/revision/timing metadata is emitted.
 * This assumes the consuming controller's characterized clone sites, not arbitrary code.
 */
export function installControllerAcceptanceObserver(registry,report,host=globalThis){
 const original=host.structuredClone;
 const frozen=(value,seen=new WeakSet())=>{if(!value||typeof value!=='object')return true;if(seen.has(value))return true;seen.add(value);return Object.isFrozen(value)&&Object.values(value).every(child=>frozen(child,seen));};
 host.structuredClone=function(value,options){
  const cloned=Reflect.apply(original,this,arguments);
  try{
   const entry=value&&typeof value==='object'&&typeof value.note==='string'?registry.get(value.note):null;
   if(entry&&!entry.accepted&&entry.status===200&&entry.bodyComplete&&frozen(value)&&JSON.stringify(value)===entry.serializedInput){
    entry.accepted=true;const at=host.performance.now();report({event:'controller_ack',operation_id:entry.operation_id,attempt:entry.attempt,at,dispatched_at:entry.dispatchedAt,acknowledgement_ms:at-entry.dispatchedAt,accepted_revision:String(BigInt(entry.expectedRevision)+1n)});
   }
  }catch{}
  return cloned;
 };
 return()=>{host.structuredClone=original;};
}
