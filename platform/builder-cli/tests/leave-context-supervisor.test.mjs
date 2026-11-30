import {test} from 'node:test';
import assert from 'node:assert/strict';
import {mkdtempSync,readFileSync,rmSync} from 'node:fs';
import {join} from 'node:path';
import {tmpdir} from 'node:os';
import {runNative} from '../scripts/leave-context-supervisor.mjs';
test('native timeout interrupts through Python finally and remains an explicit timeout',t=>{
 const root=mkdtempSync(join(tmpdir(),'context-timeout-'));t.after(()=>rmSync(root,{recursive:true,force:true}));
 const marker=join(root,'finally');
 const code=`from pathlib import Path\nimport time\ntry:\n Path(${JSON.stringify(join(root,'started'))}).write_text('started')\n time.sleep(30)\nfinally:\n Path(${JSON.stringify(marker)}).write_text('cleanup finished')\n`;
 const {result,supervision}=runNative(process.env.SCAFFOLD_PYTHON??'/usr/bin/python3',['-c',code],{encoding:'utf8'},500);
 assert.equal(readFileSync(join(root,'started'),'utf8'),'started');
 assert.equal(readFileSync(marker,'utf8'),'cleanup finished');
 assert.equal(supervision.timed_out,true);assert.equal(supervision.error_id,'ETIMEDOUT');assert.equal(supervision.requested_signal,'SIGINT');assert.notEqual(result.status,0);
});
