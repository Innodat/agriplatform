export type CadenceEvent = Record<string, any>;
export function runCadence(options: {
 editors?: number; periodMs?: number; phaseMs?: number; slots: number; phase: string;
 perform: (offer: {phase: string; editor: number; tick: number; scheduled: number; actual: number}) => Promise<void>;
 onEvent?: (event: CadenceEvent) => void; shouldStop?: () => boolean;
 clock?: {now: () => number; sleep: (ms: number) => Promise<unknown>};
}): Promise<{phase: string; configured_editors: number; period_ms: number; start_phase_ms: number; slots_per_editor: number; minimum_seconds: number; elapsed_seconds: number; events: CadenceEvent[]; failures: CadenceEvent[]; offered_edits: number}>;
