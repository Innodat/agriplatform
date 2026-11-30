import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {stripTypeScriptTypes} from 'node:module';
import {test} from 'node:test';
import {runInNewContext} from 'node:vm';

const source = readFileSync(new URL('./leave-editor-browser.ts', import.meta.url), 'utf8');

// Exercise the runner's actual timing expressions without starting Chromium or
// issuing a synthetic session. These boundaries select the full phase and the
// acknowledgement observer, leaving fixture setup out of the simulation.
function block(begin, end) {
  const first = source.indexOf(begin);
  const last = source.indexOf(end, first + begin.length);
  assert.ok(first >= 0 && last > first, begin);
  return source.slice(first, last);
}

function captured(pattern) {
  const match = source.match(pattern);
  assert.ok(match?.[1], String(pattern));
  return match[1];
}

const phase = stripTypeScriptTypes(block('const runPhase=', 'const warmupReport=') +
  "runPhase('measurement', 12);");
const requestStamp = captured(/const observed=\{route_attempt:\+\+routeAttempt,editor:n,start:([^,]+),/);
const receiptStamp = captured(/const entry=\{employees,editor:n,received_at_ms:([^,]+),/);
const withinWindow = captured(/withinWindowAcks=([^;]+);/);
const acknowledgementPoll = stripTypeScriptTypes(
  block('const deadline=', 'diagnostic.acknowledged_at_ms='),
);

function fakeClocks() {
  let elapsed = 100;
  let wall = 1_795_348_741_000;
  return {
    Date: {now: () => wall},
    runnerClock: {now: () => elapsed},
    advance(duration, step = 0) {
      elapsed += duration;
      wall += duration + step;
    },
  };
}

async function simulate({closeStep = 0, openStep = 0, drainStep = 0}) {
  const {Date, runnerClock, advance} = fakeClocks();
  const stamp = expression => runInNewContext(expression, {Date, runnerClock});
  const openTimes = [];
  const closeTimes = [];
  const acknowledgements = [];
  const transportEvents = [
    {editor: 0, event: 'ui_open_intent_completed', open_intent_id: 1},
    {editor: 0, event: 'ui_editor_ready', open_intent_id: 1},
  ];
  const performanceDiagnostics = {samples: [], cadence: [], transport_events: []};
  const request = {editor: 0, route: 'editor_open', route_attempt: 7};
  const requestStarts = [
    {editor: 0, route: 'editor_open', route_attempt: 6, start: stamp(requestStamp)},
    request,
  ];
  const page = {getByLabel: () => ({fill: async () => advance(10)})};
  const expect = () => ({toHaveValue: async () => {}, toBeEnabled: async () => {}});
  expect.poll = count => ({toBe: async expected => assert.equal(count(), expected)});
  const receiveAcknowledgement = () => acknowledgements.push({
    acknowledged_at_ms: stamp(receiptStamp),
  });
  const measurementReport = await runInNewContext(phase, {
    Date, runnerClock, assert, expect, phase: 'setup', trafficStarted: 0,
    performanceProgress: null, saveTimes: [], openTimes, closeTimes, failures: [],
    quantile: () => 0, performanceDiagnostics, setInterval: () => 0, clearInterval: () => {},
    save: () => {}, employees: 500, editors: [{page}], activities: new Map(),
    offersByNote: new Map(), workloadId: 'synthetic', latestSave: new Map(),
    transportEvents, requestStarts, editorReadinessSample: () => ({browser_ms: 600}),
    close: async () => advance(400, closeStep),
    open: async () => {
      request.start = stamp(requestStamp);
      advance(600, openStep);
    },
    saved: async () => {
      advance(150, drainStep);
      receiveAcknowledgement();
    },
    runCadence: async ({perform, onEvent}) => {
      onEvent({event: 'offer_started'});
      await perform({editor: 0, tick: 0, phase: 'measurement'});
      receiveAcknowledgement();
      advance(1);
      return {elapsed_seconds: 60};
    },
    observations: [], uniqueOperations: new Map(), acknowledgements, pendingSaveRequests: new Set(),
    validatePhaseReceipt: () => [], f: {workload_probe: false},
  });
  const within = runInNewContext(withinWindow, {measuredAcks: acknowledgements, measurementReport});
  return {
    openTimes, closeTimes,
    drainSeconds: measurementReport.observation_drain_seconds,
    withinWindow: within.length,
    readReceipts: transportEvents.filter(event => event.event === 'ui_read_completed')
      .map(event => [event.route_attempt, event.received_at_ms]),
  };
}

const expected = {
  openTimes: [600], closeTimes: [400], drainSeconds: 0.15, withinWindow: 1,
  readReceipts: [[7, 1110]],
};

test('a forward wall step cannot inflate Open or invalidate the completed read witness', async () => {
  assert.deepEqual(await simulate({openStep: 2677}), expected);
});

test('backward wall steps cannot shorten Close or move a drained acknowledgement into the offer window', async () => {
  assert.deepEqual(await simulate({closeStep: -3000, drainStep: -2400}), expected);
});

async function pollAcknowledgement(elapsedBeforeResume) {
  const {Date, runnerClock, advance} = fakeClocks();
  const transportEvents = [];
  await runInNewContext(`(async () => { ${acknowledgementPoll} })()`, {
    Date, runnerClock, assert, transportEvents, n: 0,
    observed: {operation_id: 'synthetic', attempt: 1},
    delay: async () => {
      advance(elapsedBeforeResume, 40_000);
      transportEvents.push({editor: 0, operation_id: 'synthetic', attempt: 1, event: 'controller_ack'});
    },
  });
}

test('the acknowledgement poll keeps the 35-second elapsed deadline across a wall step', async () => {
  await pollAcknowledgement(34_999);
  await assert.rejects(pollAcknowledgement(35_000), /controller_acceptance_not_observed/);
});

test('epoch time is read only for the synthetic session expiry', () => {
  const expiry = captured(/assert\.ok\((subject\.expires_at[^,]+),'native_session_expired'\)/);
  const readEpoch = /\bDate\.now\(\)/g;
  assert.equal([...expiry.matchAll(readEpoch)].length, 1);
  assert.equal([...source.matchAll(readEpoch)].length, 1);
  const {Date, runnerClock} = fakeClocks();
  const nowInSeconds = Date.now() / 1000;
  for (const [offset, valid] of [[1, true], [0, false], [-1, false]]) {
    const subject = {expires_at: nowInSeconds + offset};
    assert.equal(runInNewContext(expiry, {Date, runnerClock, subject}), valid);
  }
});
