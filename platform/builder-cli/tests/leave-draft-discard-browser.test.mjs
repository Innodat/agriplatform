import { chromium, expect } from '@playwright/test';
import { randomUUID } from 'node:crypto';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { spawn } from 'node:child_process';
import { createServer } from 'node:net';
import { before, after, test } from 'node:test';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const web = process.env.LEAVE_DISCARD_WEB_DIR ?? fileURLToPath(new URL('../../../apps/leave/web/', import.meta.url));
const source = '11111111-1111-4111-8111-111111111111';
const target = '22222222-2222-4222-8222-222222222222';
const draftId = '33333333-3333-4333-8333-333333333333';
const organizations = [
  { org_id: source, name: 'Source organization', membership_id: '1' },
  { org_id: target, name: 'Target organization', membership_id: '2' },
];
const date = { text: '', format: 'dmy_numeric_v1' };
const initialDraft = {
  state: 'active', org_id: source, draft_id: draftId, revision: '1',
  editability: { status: 'editable' }, setup_notices: [], updated_at: '2026-11-25T00:00:00Z',
  input: {
    input_version: 1, leave_type_id: null, duration_mode: null, note: 'Saved source note',
    full_days: { start: date, end: date }, half_day: { date },
    hours: { date, duration: { text: '', format: 'decimal_hours_dot_v1' } },
  },
};
function draftContext(org, draft, generation, editable) {
  return {
    status: 'ready', org_id: org, employment_id: org,
    editability: editable ? { status: 'editable' } : { status: 'read_only', reason: 'permission_missing' },
    setup_notices: [], scope_generation: generation,
    active_draft: draft ? { draft_id: draft.draft_id, revision: draft.revision } : null,
  };
}

let vite, browser, origin;
before(async () => {
  const reservation = createServer().listen(0, '127.0.0.1');
  await once(reservation, 'listening');
  const { port } = reservation.address();
  await new Promise(resolve => reservation.close(resolve));
  origin = 'http://127.0.0.1:' + port;
  vite = spawn(process.execPath, [join(web, 'node_modules/vite/bin/vite.js'), '--host', '127.0.0.1', '--port', String(port), '--strictPort'], { cwd: web, stdio: 'ignore' });
  for (let attempt = 0; attempt < 80; attempt++) {
    if (vite.exitCode !== null) throw Error('Leave Vite server exited during setup');
    if (await fetch(origin).then(response => response.ok, () => false)) break;
    await new Promise(resolve => setTimeout(resolve, 50));
  }
  assert.ok((await fetch(origin)).ok);
  browser = await chromium.launch({ headless: true });
});
after(async () => {
  try {
    await browser?.close();
  } finally {
    if (vite?.exitCode === null && vite.signalCode === null) {
      const exited = once(vite, 'exit');
      vite.kill('SIGTERM');
      await exited;
    }
  }
});

function failure(route, error_id, status) {
  return route.fulfill({ status, json: { error_id, error: 'Synthetic owner diagnostic', details: {} } });
}

async function fixture(options = {}) {
  const context = await browser.newContext(options.viewport ? { viewport: options.viewport } : {});
  const trace = { saves: [], discards: [], lookups: [], reads: [], starts: [], contextReads: [] };
  const drafts = new Map([[draftId, structuredClone(initialDraft)]]);
  const operations = new Map();
  let generation = '0';
  const editable = options.editable ?? true;
  if (!editable) drafts.get(draftId).editability = { status: 'read_only', reason: 'permission_missing' };
  const conflict = (route, revision) => route.fulfill({ status: 409, json: {
    error_id: 'leave.draft_revision_conflict', error: 'Synthetic revision conflict', details: { current_revision: revision },
  } });
  const discarded = (route, draft_id) => route.fulfill({ status: 409, json: {
    error_id: 'leave.draft_discarded', error: 'Synthetic closed draft', details: { draft_id },
  } });
  const result = (command, target, disposition) => ({
    command, disposition, draft_id: target.draft_id, revision: target.revision, scope_generation: generation,
  });
  const remember = (body, result) => {
    const receipt = { status: 'committed', operation_id: body.operation_id, result };
    operations.set(body.operation_id, { body, receipt });
    return receipt;
  };
  const closeDraft = target => {
    const closed = {
      org_id: source, draft_id: target.draft_id, state: 'discarded',
      revision: String(BigInt(target.revision) + 1n), discarded_at: '2026-11-25T00:00:01Z',
    };
    generation = String(BigInt(generation) + 1n);
    drafts.set(target.draft_id, closed);
    return closed;
  };
  try {
    // Real components, controllers and API adapter consume synthetic HTTP and session boundaries.
    await context.route('**/src/leave-session.ts*', route => route.fulfill({
      contentType: 'text/javascript',
      body: `
        import { createLeaveClient } from '/src/api/leave.ts';
        import { createEntryNavigation } from '/src/leave-controller.ts';
        export const leaveClient = createLeaveClient(), leaveNavigation = createEntryNavigation();
        let account = '${source}', execution = new AbortController();
        const listeners = new Set();
        const authorized = organizations => ({kind: 'authorized', context: {organizations, next_cursor: null}});
        const offered = ${JSON.stringify(organizations)};
        let state = {revision: 1, state: authorized(offered)};
        window.addEventListener('test-account-change', () => {
          execution.abort();
          execution = new AbortController();
          account = '${target}';
          state = {revision: state.revision + 1, state: authorized(offered)};
          for (const listener of listeners) listener();
        });
        export const leaveSession = {
          configured: true, subscribe(listener) { listeners.add(listener); return () => listeners.delete(listener); },
          snapshot: () => state, start() {},
          acquire() {
            const {signal} = execution;
            return {session: {access_token: 'synthetic', account_id: account},
              signal, isCurrent: () => !signal.aborted, release() {}};
          },
          signOut() {},
          retry() {
            execution.abort();
            state = {revision: state.revision + 1, state: {kind: 'authentication_required'}};
            for (const listener of listeners) listener();
          }
        };
      `,
    }));
    await context.route('**/v1/me/apps**', route => route.fulfill({ json: { apps: [] } }));
    await context.route('**/api/v1/**', async route => {
      const pathname = new URL(route.request().url()).pathname;
      const parts = pathname.split('/');
      const org = parts[4], targetDraft = drafts.get(parts[6]);
      const active = org === source ? [...drafts.values()].find(draft => draft.state === 'active') : undefined;
      const current = draftContext(org, active, org === source ? generation : '0', editable);
      if (pathname.endsWith('/context/selection')) {
        const body = route.request().postDataJSON();
        return route.fulfill({ json: {
          status: 'committed', operation_id: body.operation_id,
          result: { command: 'select_organization', org_id: org, event_id: randomUUID() },
        } });
      }
      if (pathname.includes('/operations/')) {
        const operation = parts.at(-1);
        trace.lookups.push(operation);
        const json = operations.get(operation)?.receipt ?? { status: 'unresolved', operation_id: operation };
        return options.lookup ? options.lookup(route, json) : route.fulfill({ json });
      }
      if (pathname.endsWith('/me/draft-context')) {
        trace.contextReads.push(org);
        return options.draftContext ? options.draftContext(route, current) : route.fulfill({ json: current });
      }
      if (pathname.endsWith('/editor')) {
        assert.equal(org, source);
        const json = { context: current, draft: targetDraft };
        if (targetDraft.state === 'active') {
          json.choices = { choices: [], next_cursor: null, selected: { status: 'not_requested' } };
        }
        return route.fulfill({ json });
      }
      if (parts[5] === 'drafts' && parts.length === 7) {
        trace.reads.push(parts[6]);
        return route.fulfill({ json: targetDraft });
      }
      if (pathname.endsWith('/input') || pathname.endsWith('/discard')) {
        assert.equal(org, source);
        const body = route.request().postDataJSON();
        const save = pathname.endsWith('/input');
        (save ? trace.saves : trace.discards).push(body);
        const apply = (reply = json => route.fulfill({ json })) => {
          const prior = operations.get(body.operation_id);
          if (prior) {
            assert.deepEqual(body, prior.body);
            return reply(prior.receipt);
          }
          const draft = drafts.get(parts[6]);
          if (draft.state === 'discarded') return discarded(route, draft.draft_id);
          if (body.expected_revision !== draft.revision) return conflict(route, draft.revision);
          const updated = save
            ? { ...draft, input: body.input, revision: String(BigInt(draft.revision) + 1n) }
            : closeDraft(draft);
          drafts.set(draft.draft_id, updated);
          return reply(remember(body, result(save ? 'save' : 'discard', updated, save ? 'saved' : 'discarded')));
        };
        const behavior = save ? options.save : options.discard;
        return behavior ? behavior(route, apply, body) : apply();
      }
      if (pathname.endsWith('/draft/start')) {
        const body = route.request().postDataJSON();
        trace.starts.push(body);
        assert.equal(body.expected_scope_generation, generation);
        const draft = active ?? {
          ...structuredClone(initialDraft), draft_id: randomUUID(),
          input: { ...structuredClone(initialDraft.input), note: '' },
        };
        drafts.set(draft.draft_id, draft);
        return route.fulfill({ json: remember(body, result('start', draft, active ? 'resumed' : 'created')) });
      }
      if (pathname.endsWith('/language')) return route.fulfill({ json: { preferred_locale: 'pt', revision: '1' } });
      if (pathname === '/api/v1/me/organizations') return route.fulfill({ json: { organizations, next_cursor: null } });
      throw Error('Unexpected Leave route ' + pathname);
    });
    const page = await context.newPage();
    const editor = page.getByRole(options.viewport ? 'region' : 'dialog', { name: 'Apply for leave' });
    return {
      context, page, editor, trace,
      discard: editor.getByRole('button', { name: 'Discard draft', exact: true }),
      prompt: page.getByRole('alertdialog', { name: 'Discard draft?', exact: true }),
      async confirm() {
        await this.discard.click();
        await this.prompt.getByRole('button', { name: 'Discard draft', exact: true }).click();
      },
      async returned() {
        await expect(page.getByRole('heading', { name: 'My Leave', exact: true })).toBeVisible();
        await expect(page.getByRole('button', { name: 'Open application' })).toHaveCount(0);
        await expect(page).toHaveURL(origin + '/organizations/' + source);
      },
      saveElsewhere(note) {
        const draft = drafts.get(draftId);
        drafts.set(draftId, { ...draft, revision: String(BigInt(draft.revision) + 1n), input: { ...draft.input, note } });
      },
      discardElsewhere() { closeDraft(drafts.get(draftId)); },
      note: editor.getByLabel('Note (optional)'),
      async open() {
        await page.goto(origin + '/organizations/' + source + '/drafts/' + draftId);
        await expect(editor.getByLabel('Note (optional)')).toHaveValue('Saved source note');
      },
    };
  } catch (error) {
    await context.close();
    throw error;
  }
}


test('discard asks for explicit confirmation and Cancel keeps local input and restores focus', async () => {
  const f = await fixture();
  try {
    await f.open();
    const opener = f.editor.getByRole('button', { name: 'Discard draft', exact: true });
    await expect(opener).toBeVisible({ timeout: 2500 });
    await f.note.fill('An unsaved edit');
    await opener.click();
    const prompt = f.page.getByRole('alertdialog', { name: 'Discard draft?', exact: true });
    await expect(prompt).toContainText('saved draft');
    await expect(prompt).toContainText('unsaved changes');
    const cancel = prompt.getByRole('button', { name: 'Cancel', exact: true });
    await expect(cancel).toBeFocused();
    await cancel.click();
    await expect(f.note).toHaveValue('An unsaved edit');
    await expect(opener).toBeFocused();
    assert.deepEqual(f.trace.discards, []);
    await expect.poll(() => f.trace.saves.length).toBe(1);
    assert.equal(f.trace.saves[0].input.note, 'An unsaved edit');
  } finally {
    await f.context.close();
  }
});

test('discard waits for an in-flight Save and uses its acknowledged guard without saving newer typing', async () => {
  const release = Promise.withResolvers();
  const f = await fixture({ async save(_route, apply) { await release.promise; return apply(); } });
  try {
    await f.open();
    await f.note.fill('Operation in flight');
    await expect.poll(() => f.trace.saves.length).toBe(1);
    await f.note.fill('Newer unsent edit');
    await f.discard.click();
    await expect(f.prompt).toBeVisible();
    // The latest input is already due by the time the first Save settles.
    await new Promise(resolve => setTimeout(resolve, 1200));
    await f.prompt.getByRole('button', { name: 'Discard draft' }).click();
    assert.deepEqual(f.trace.discards, []);
    release.resolve();
    await f.returned();
    assert.equal(f.trace.saves.length, 1);
    assert.equal(f.trace.discards.length, 1);
    assert.deepEqual(Object.keys(f.trace.discards[0]).sort(), ['expected_revision', 'operation_id']);
    assert.equal(f.trace.discards[0].expected_revision, '2');
    assert.notEqual(f.trace.discards[0].operation_id, f.trace.saves[0].operation_id);
    assert.deepEqual(f.trace.starts, []);
  } finally {
    release.resolve();
    await f.context.close();
  }
});

test('an unresolved Save blocks discard until the identical Save operation is recovered', async () => {
  const f = await fixture({
    save: (route, apply) => allowSave ? apply() : route.abort('failed'),
  });
  let allowSave = false;
  try {
    await f.open();
    await f.note.fill('Exact original Save payload');
    await expect.poll(() => f.trace.lookups.length).toBe(3);
    await expect(f.editor.getByText('Changes not saved', { exact: true })).toBeVisible();
    await f.note.fill('Later unsent edit');
    await f.confirm();
    const blocked = f.page.getByRole('alertdialog', { name: 'Your last save could not be confirmed.' });
    await expect(blocked).toBeVisible();
    assert.deepEqual(f.trace.discards, []);
    assert.equal(f.trace.saves.length, 3);
    assert.ok(f.trace.saves.every(operation => operation.operation_id === f.trace.saves[0].operation_id));
    allowSave = true;
    await blocked.getByRole('button', { name: 'Retry save' }).click();
    await f.returned();
    assert.equal(f.trace.saves.length, 4);
    for (const attempted of f.trace.saves) assert.deepEqual(attempted, f.trace.saves[0]);
    assert.equal(f.trace.saves[0].input.note, 'Exact original Save payload');
    assert.equal(f.trace.discards[0].expected_revision, '2');
  } finally {
    await f.context.close();
  }
});

test('a pending Save revision conflict keeps local input and cancels confirmed discard', async () => {
  const release = Promise.withResolvers();
  const f = await fixture({ async save(_route, apply) { await release.promise; return apply(); } });
  try {
    await f.open();
    await f.note.fill('Local input from losing Save');
    await expect.poll(() => f.trace.saves.length).toBe(1);
    f.saveElsewhere('Saved elsewhere');
    await f.confirm();
    release.resolve();
    const review = f.editor.getByRole('button', { name: 'Review saved draft' });
    await expect(review).toBeFocused();
    await expect(f.note).toHaveValue('Local input from losing Save');
    assert.deepEqual(f.trace.discards, []);
    await review.click();
    await expect(f.note).toHaveValue('Saved elsewhere');
    assert.deepEqual(f.trace.discards, []);
    await f.confirm();
    await f.returned();
    assert.equal(f.trace.discards[0].expected_revision, '2');
  } finally {
    release.resolve();
    await f.context.close();
  }
});

test('a stale discard keeps input and requires review and fresh confirmation before deleting', async () => {
  const f = await fixture();
  try {
    await f.open();
    await f.note.fill('Local input to preserve after conflict');
    await f.discard.click();
    f.saveElsewhere('A later revision saved elsewhere');
    await f.prompt.getByRole('button', { name: 'Discard draft' }).click();
    const review = f.editor.getByRole('button', { name: 'Review saved draft' });
    await expect(review).toBeFocused();
    await expect(f.note).toHaveValue('Local input to preserve after conflict');
    assert.equal(f.trace.discards[0].expected_revision, '1');
    await review.click();
    await expect(f.note).toHaveValue('A later revision saved elsewhere');
    assert.equal(f.trace.discards.length, 1);
    await f.confirm();
    await f.returned();
    assert.equal(f.trace.discards[1].expected_revision, '2');
    assert.notEqual(f.trace.discards[1].operation_id, f.trace.discards[0].operation_id);
    assert.deepEqual(f.trace.saves, []);
  } finally {
    await f.context.close();
  }
});

test('a lost discard acknowledgement uses one operation, then Apply opens an empty replacement', async () => {
  let allowReply = false;
  const f = await fixture({
    discard: (route, apply) => apply(() => route.abort('failed')),
    lookup(route, receipt) {
      // The controlled failure hides an already committed, scoped receipt.
      assert.equal(receipt.status, 'committed');
      const json = allowReply ? receipt : { status: 'unresolved', operation_id: receipt.operation_id };
      return route.fulfill({ json });
    },
  });
  try {
    await f.open();
    await f.note.fill('Input to delete without preserving it');
    await f.confirm();
    const unresolved = f.page.getByRole('alertdialog', { name: 'Discard could not be confirmed.' });
    await expect(unresolved.getByRole('button', { name: 'Retry discard' })).toBeFocused();
    for (const button of await f.editor.getByRole('button', { name: 'Close', exact: true }).all()) {
      assert.equal(await button.evaluate(element => Boolean(element.closest('[inert]'))), true);
    }
    await f.page.keyboard.press('Escape');
    await expect(unresolved).toBeVisible();
    assert.deepEqual(f.trace.saves, []);
    assert.deepEqual(f.trace.starts, []);
    assert.equal(f.trace.discards.length, 2);
    const operation = f.trace.discards[0].operation_id;
    assert.deepEqual(f.trace.discards[0], f.trace.discards[1]);
    assert.deepEqual(f.trace.lookups, [operation, operation, operation]);
    allowReply = true;
    await unresolved.getByRole('button', { name: 'Retry discard' }).click();
    await f.returned();
    assert.deepEqual(f.trace.lookups, [operation, operation, operation, operation]);
    assert.equal(f.trace.discards.length, 2);
    assert.deepEqual(f.trace.starts, []);
    await f.page.getByRole('button', { name: 'Apply for leave' }).click();
    await expect(f.note).toHaveValue('');
    assert.equal(f.trace.starts.length, 1);
    assert.equal(f.trace.starts[0].expected_scope_generation, '1');
    assert.notEqual(new URL(f.page.url()).pathname.split('/').at(-1), draftId);
  } finally {
    await f.context.close();
  }
});

test('another tab can close the same draft first without letting stale UI create a replacement', async () => {
  const refresh = Promise.withResolvers();
  const f = await fixture({
    async draftContext(route, value) {
      await refresh.promise;
      return route.fulfill({ json: value });
    },
  });
  try {
    await f.open();
    f.discardElsewhere();
    await f.confirm();
    await expect(f.editor.getByText('This application was discarded elsewhere.', { exact: false })).toBeVisible();
    await f.editor.getByRole('button', { name: 'Back to My Leave' }).click();
    await expect.poll(() => f.trace.contextReads.length).toBe(1);
    await expect(f.page.getByRole('button', { name: 'Open application' })).toHaveCount(0, { timeout: 400 });
    refresh.resolve();
    await f.returned();
    await expect(f.page.getByRole('heading', { name: 'My Leave', exact: true })).toBeFocused();
    assert.equal(f.trace.discards.length, 1);
    assert.deepEqual(f.trace.starts, []);
  } finally {
    refresh.resolve();
    await f.context.close();
  }
});

test('read-only drafts expose no discard action and current denial removes private input', async () => {
  const readOnly = await fixture({ editable: false });
  try {
    await readOnly.open();
    await expect(readOnly.discard).toHaveCount(0);
  } finally {
    await readOnly.context.close();
  }
  const f = await fixture({ discard: route => failure(route, 'access_denied', 403) });
  try {
    await f.open();
    await f.confirm();
    await expect(f.editor.getByRole('alert')).toHaveText('You do not currently have access to this application.');
    await expect(f.note).toHaveCount(0);
    await expect(f.page.getByRole('button', { name: 'Open application' })).toHaveCount(0);
    await expect(f.page).toHaveURL(origin + '/organizations/' + source + '/drafts/' + draftId);
    assert.deepEqual(f.trace.lookups, []);
    assert.deepEqual(f.trace.starts, []);
  } finally {
    await f.context.close();
  }
});

test('a late discard reply cannot navigate a replacement account sharing organization access', async () => {
  const release = Promise.withResolvers();
  const f = await fixture({ async discard(_route, apply) { await release.promise; return apply(); } });
  try {
    await f.open();
    await f.confirm();
    await expect.poll(() => f.trace.discards.length).toBe(1);
    await f.page.evaluate(() => window.dispatchEvent(new Event('test-account-change')));
    await expect(f.page).toHaveURL(origin + '/');
    release.resolve();
    await expect(f.note).toHaveCount(0);
    await expect(f.page.getByRole('alertdialog')).toHaveCount(0);
    await expect(f.page).toHaveURL(origin + '/');
    assert.deepEqual(f.trace.starts, []);
  } finally {
    release.resolve();
    await f.context.close();
  }
});

test('mobile confirmation preserves the task and prefers safe Cancel focus', async () => {
  const f = await fixture({ viewport: { width: 390, height: 740 } });
  try {
    await f.open();
    await f.discard.click();
    const cancel = f.prompt.getByRole('button', { name: 'Cancel' });
    await expect(cancel).toBeFocused();
    assert.equal(await f.note.evaluate(element => Boolean(element.closest('[inert]'))), true);
    await f.page.keyboard.press('Shift+Tab');
    await expect(f.prompt.getByRole('button', { name: 'Discard draft' })).toBeFocused();
    await cancel.click();
    await expect(f.discard).toBeFocused();
    await expect(f.note).toHaveValue('Saved source note');
    assert.deepEqual(f.trace.discards, []);
  } finally {
    await f.context.close();
  }
});
