export type ProofOptions={mode:'short'|'probe'|'full'|'correctness'|'seed';reusePrepared:string|null;slowBaseline:boolean;setup:boolean};
export function parseProofOptions(argv:string[]):ProofOptions;
export type WorkloadPlan={mode:string;scales:number[];editors:number;periodMs:number;phaseMs:number;warmupTicks:number;measurementTicks:number;expectedMeasuredOffers:number;minimumJourneys:number;performanceQualified:boolean;limitations:string};
export function workloadPlan(options?:{mode?:string}):WorkloadPlan;
export function validatePhaseReceipt(receipt:any):string[];
export function validateWorkloadResult(plan:WorkloadPlan,result:any):Record<string,unknown>[];
