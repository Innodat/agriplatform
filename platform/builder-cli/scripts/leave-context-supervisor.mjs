import {spawnSync} from 'node:child_process';

// SIGINT reaches the Python fixture's existing bounded finally cleanup. A timed
// out run remains failed even when that cleanup completes successfully.
export function runNative(executable,args,options,timeout=600000){
 const result=spawnSync(executable,args,{...options,timeout,killSignal:'SIGINT'});
 return {result,supervision:{timeout_ms:timeout,timed_out:result.error?.code==='ETIMEDOUT',error_id:result.error?.code??null,requested_signal:result.error?.code==='ETIMEDOUT'?'SIGINT':null,exit_code:result.status,terminal_signal:result.signal}};
}
