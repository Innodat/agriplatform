import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {createServer} from 'vite';
import {chromium,expect} from '@playwright/test';
const fixture=new URL('.',import.meta.url).pathname;
let server,browser,origin;
test.before(async()=>{server=await createServer({root:fixture,configFile:false,server:{host:'127.0.0.1',port:0,fs:{allow:[new URL('../../../',import.meta.url).pathname]}},plugins:[{name:'task-date-controls-page',configureServer(server){server.middlewares.use((req,res,next)=>{if(req.url?.startsWith('/controls')){res.setHeader('content-type','text/html');res.end('<div id="root"></div><script type="module" src="/task-date-controls.fixture.tsx"></script>');}else next();});}}]});await server.listen();origin=server.resolvedUrls.local[0];browser=await chromium.launch({headless:true});});
test.after(async()=>{await browser?.close();await server?.close();});
test('controlled native calendar clearing propagates empty while typed incomplete text and calendar grammar stay exact',async()=>{
 const page=await browser.newPage();try{await page.goto(origin+'controls');const typed=page.getByRole('textbox',{name:'Date',exact:true}),calendar=page.getByLabel('Calendar for date',{exact:true});await expect(typed).toHaveValue('02/10/2026');await expect(calendar).toHaveValue('2026-10-02');
  await calendar.fill('');await expect(typed).toHaveValue('');assert.deepEqual(await page.evaluate(()=>window.dateCalls),['']);
  await typed.fill('24/09/');await expect(typed).toHaveValue('24/09/');await expect(calendar).toHaveValue('');assert.equal((await page.evaluate(()=>window.dateCalls)).at(-1),'24/09/');
  await calendar.fill('2026-10-03');await expect(typed).toHaveValue('03/10/2026');await expect(calendar).toHaveValue('2026-10-03');
 }finally{await page.close();}
});
function boundaryAssertion(surface){const source=readFileSync(new URL('../../builder-cli/scripts/leave-editor-browser.ts',import.meta.url),'utf8'),start=`// BEGIN forward-${surface}-boundary`,end=`// END forward-${surface}-boundary`;assert.equal(source.split(start).length,2,'actual maintained/fresh browser journey must assert '+surface+' forward boundary');const body=source.split(start)[1].split(end)[0];assert.ok(body.includes("keyboard.press('Tab')"));return new Function('page','expect','return (async()=>{'+body+'})();');}
for(const [surface,mode]of [['editor','task'],['confirmation','confirmation']])test('actual '+surface+' final action Tabs to its exact first control; the assertion detects an escaped focus',async()=>{
 const assertBoundary=boundaryAssertion(surface),page=await browser.newPage({viewport:{width:1280,height:850}});try{await page.goto(origin+'controls?mode='+mode);await expect(page.getByRole(mode==='task'?'dialog':'alertdialog')).toBeVisible();await assertBoundary(page,expect);
  await page.evaluate(()=>{const outside=document.createElement('button');outside.textContent='Focus escape sentinel';document.body.append(outside);document.addEventListener('keydown',event=>{if(event.key==='Tab'&&!event.shiftKey)event.stopPropagation();},true);});
  await assert.rejects(assertBoundary(page,expect),'forward-boundary assertion must fail when task containment is suppressed');
  await expect(page.getByRole('button',{name:'Focus escape sentinel',exact:true})).toBeFocused();
 }finally{await page.close();}
});
