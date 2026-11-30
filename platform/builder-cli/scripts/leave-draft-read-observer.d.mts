export function findSupersededContextRead(request:Record<string,any>,events:Record<string,any>[]):Record<string,any>|null;
export function installOpenIntentObserver(report:(event:Record<string,any>)=>void,host?:any):{current:()=>number|undefined;dispose:()=>void};
export function findCompletedContextRead(request:Record<string,any>,events:Record<string,any>[]):Record<string,any>|null;
export function instrumentDraftContextSource(source:string,sourceSha256:string):string;
export function installContextReadAcceptanceObserver(report:(event:Record<string,any>)=>void,host?:any):{bindRequest:(routeAttempt:number,path:string)=>void;dispose:()=>void};

export function editorReadinessSample(events:Record<string,any>[],editor:number,intent:number):Record<string,any>|null;
export function installEditorReadinessObserver(report:(event:Record<string,any>)=>void,host?:any):{current:()=>number|null;observe:(event:Record<string,any>)=>void;dispose:()=>void};
