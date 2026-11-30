/** Proof success requires observed graceful termination, after all cleanup attempts. */
export function finishBrowserProof(report,shutdown,publish){
 const browser=shutdown.browser,vite=shutdown.vite;
 const browserStopped=browser&&!browser.forced&&browser.exit_code===0&&browser.signal===null;
 const viteStopped=vite&&!vite.forced&&([0,143].includes(vite.exit_code)&&vite.signal===null||vite.exit_code===null&&vite.signal==='SIGTERM');
 const clean=!shutdown.termination_requested&&browserStopped&&viteStopped&&shutdown.proxy_closed===true;
 const result={...report,status:report.status==='passed'&&clean?'passed':'failed',shutdown};publish(result);return result.status==='passed';
}
