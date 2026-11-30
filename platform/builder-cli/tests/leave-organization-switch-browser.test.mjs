import { chromium, expect } from '@playwright/test';
import assert from 'node:assert/strict';
import { once } from 'node:events';
import { spawn } from 'node:child_process';
import { createServer } from 'node:net';
import { before, after, test } from 'node:test';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

const web = process.env.LEAVE_SWITCH_WEB_DIR ?? fileURLToPath(new URL('../../../apps/leave/web/', import.meta.url));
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
function draftContext(org, draft) {
  return {
    status: 'ready', org_id: org, employment_id: org, editability: { status: 'editable' },
    setup_notices: [], scope_generation: '0', active_draft: draft,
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
  const trace = { saves: [], draftLookups: [], draftReads: [], selections: [], lookups: [], contextReads: [], starts: [], stored: structuredClone(initialDraft) };
  const saveReceipts = new Map();
  try {
    if (options.denyAtSaveCompletion) {
      await context.route('**/src/draft-editor-controller.ts*', async route => {
        const response = await route.fetch();
        const body = await response.text();
        const original = 'export function createDraftEditorController(';
        assert.ok(body.includes(original), 'fixture must intercept the real editor controller');
        await route.fulfill({ response, body: body.replace(original, 'function createOriginalController(') + `
          export function createDraftEditorController(options) {
            const controller = createOriginalController({...options, publish(state) {
              options.publish(state);
              // A protected read has already ended by the time React handles the Save result.
              if (state.status === 'saved' && state.exit === 'closed') controller.protectedFailure('access_denied');
            }});
            return controller;
          }
        ` });
      });
    }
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
        const offered = ${JSON.stringify(options.organizations ?? organizations)};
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
      const org = pathname.split('/')[4];
      const active = org === source ? { draft_id: draftId, revision: trace.stored.revision } : null;
      if (pathname.endsWith('/context/selection')) {
        const body = route.request().postDataJSON();
        trace.selections.push({ org, body });
        const receipt = {
          status: 'committed', operation_id: body.operation_id,
          result: { command: 'select_organization', org_id: org, event_id: crypto.randomUUID() },
        };
        if (org === target && options.selectTarget) return options.selectTarget(route, receipt);
        return route.fulfill({ json: receipt });
      }
      if (pathname.includes('/context/operations/')) {
        assert.equal(org, target);
        const operation = pathname.split('/').at(-1);
        trace.lookups.push({ org, operation });
        assert.ok(options.lookupTarget, 'unexpected target lookup');
        return options.lookupTarget(route, operation);
      }
      if (pathname.includes('/operations/')) {
        assert.equal(org, source);
        const operation = pathname.split('/').at(-1);
        trace.draftLookups.push(operation);
        assert.ok(options.lookupSave, 'unexpected draft lookup');
        return options.lookupSave(route, operation);
      }
      if (pathname.endsWith('/editor')) {
        assert.equal(org, source);
        trace.draftReads.push(org);
        return route.fulfill({ json: {
          context: draftContext(org, active), draft: trace.stored,
          choices: { choices: [], next_cursor: null, selected: { status: 'not_requested' } },
        } });
      }
      if (pathname.endsWith('/me/draft-context')) {
        trace.contextReads.push(org);
        const json = draftContext(org, active);
        if (org === source && options.readSource) return options.readSource(route, json);
        return route.fulfill({ json });
      }
      if (pathname.endsWith('/input')) {
        assert.equal(org, source);
        const body = route.request().postDataJSON();
        const prior = saveReceipts.get(body.operation_id);
        if (prior) {
          assert.deepEqual(body, prior.command);
          return route.fulfill({ json: prior.receipt });
        }
        trace.saves.push(body);
        if (body.expected_revision !== trace.stored.revision) return route.fulfill({ status: 409, json: {
          error_id: 'leave.draft_revision_conflict', error: 'Synthetic revision conflict', details: { current_revision: trace.stored.revision },
        } });
        const commit = () => {
          trace.stored = { ...trace.stored, input: body.input, revision: String(Number(trace.stored.revision) + 1) };
          const receipt = {
            status: 'committed', operation_id: body.operation_id,
            result: { command: 'save', draft_id: draftId, disposition: 'saved', revision: trace.stored.revision, scope_generation: '0' },
          };
          saveReceipts.set(body.operation_id, { command: body, receipt });
          return receipt;
        };
        if (options.save) return options.save(route, commit);
        return route.fulfill({ json: commit() });
      }
      if (pathname.endsWith('/draft/start')) trace.starts.push(org);
      if (pathname.endsWith('/language')) return route.fulfill({ json: { preferred_locale: 'pt', revision: '1' } });
      throw Error('Unexpected Leave route ' + pathname);
    });
    const page = await context.newPage();
    const editor = page.getByRole(options.viewport ? 'region' : 'dialog', { name: 'Apply for leave' });
    return {
      context, page, editor, trace,
      note: editor.getByLabel('Note (optional)'),
      chooser: editor.getByRole('combobox', { name: 'Choose organization' }),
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

const forOrg = (trace, org) => trace.selections.filter(selection => selection.org === org).map(selection => selection.body);
const heading = (page, org) => page.getByRole('heading', { name: org === source ? 'Source organization' : 'Target organization', exact: true });
const myLeave = page => page.getByRole('heading', { name: 'My Leave', exact: true });

test('editing in A waits for the latest A save acknowledgement before requesting B', async () => {
  const first = Promise.withResolvers(), latest = Promise.withResolvers();
  const releases = [first, latest];
  let writes = 0;
  const f = await fixture({
    async save(route, commit) {
      const receipt = commit();
      await releases[writes++].promise;
      await route.fulfill({ json: receipt });
    },
  });
  try {
    await f.open();
    await expect(f.chooser).toBeVisible({ timeout: 2500 });
    await expect(f.chooser).toHaveValue(source);
    await f.note.fill('First source edit');
    await expect.poll(() => f.trace.saves.length).toBe(1);
    await f.chooser.selectOption(target);
    assert.deepEqual(forOrg(f.trace, target), []);
    await f.note.fill('Latest source input');
    await expect(f.note).toHaveValue('Latest source input');
    first.resolve();
    await expect.poll(() => f.trace.saves.length).toBe(2);
    assert.deepEqual(forOrg(f.trace, target), []);
    assert.deepEqual(f.trace.saves.map(save => save.expected_revision), ['1', '2']);
    assert.notEqual(f.trace.saves[0].operation_id, f.trace.saves[1].operation_id);
    latest.resolve();
    await expect(heading(f.page, target)).toBeFocused();
    await expect(myLeave(f.page)).toBeVisible();
    await expect(f.page.getByLabel('Note (optional)')).toHaveCount(0);
    await expect(f.page.getByRole('button', { name: 'Open application' })).toHaveCount(0);
    assert.equal(f.trace.stored.input.note, 'Latest source input');
    assert.equal(f.trace.stored.revision, '3');
    assert.deepEqual(Object.keys(forOrg(f.trace, target)[0]), ['operation_id']);
    assert.equal(forOrg(f.trace, target).length, 1);
    assert.deepEqual(f.trace.starts, []);
    assert.equal(new URL(f.page.url()).pathname, '/organizations/' + target);
  } finally {
    first.resolve();
    latest.resolve();
    await f.context.close();
  }
});

test('Stay after a known Save failure restores source input and inline Retry, and Switch anyway keeps the last saved revision', async () => {
  let allowSave = false;
  const f = await fixture({
    save: (route, commit) => allowSave ? route.fulfill({ json: commit() }) : failure(route, 'validation_failed', 422),
  });
  try {
    await f.open();
    await f.note.fill('Retained for Retry');
    await f.chooser.selectOption(target);
    const confirm = f.page.getByRole('alertdialog', { name: 'Your latest changes may not be saved. Switch anyway?' });
    await expect(confirm.getByRole('button', { name: 'Stay', exact: true })).toBeFocused();
    assert.deepEqual(forOrg(f.trace, target), []);
    await confirm.getByRole('button', { name: 'Stay', exact: true }).click();
    await expect(f.chooser).toBeFocused();
    await expect(f.chooser).toHaveValue(source);
    await expect(f.note).toHaveValue('Retained for Retry');
    await expect(f.editor.getByText('Changes not saved', { exact: true })).toBeVisible();
    allowSave = true;
    await f.editor.getByRole('button', { name: 'Retry', exact: true }).click();
    await expect(f.editor.getByText('Draft saved', { exact: true })).toBeVisible();
    assert.equal(f.trace.stored.input.note, 'Retained for Retry');
    assert.equal(f.trace.stored.revision, '2');
    allowSave = false;
    await f.note.fill('Abandoned typing');
    await f.chooser.selectOption(target);
    await confirm.getByRole('button', { name: 'Switch anyway', exact: true }).click();
    await expect(heading(f.page, target)).toBeVisible();
    await expect(f.page.getByLabel('Note (optional)')).toHaveCount(0);
    await f.page.getByRole('combobox', { name: 'Choose organization' }).selectOption(source);
    await f.page.getByRole('button', { name: 'Open application' }).click();
    await expect(f.note).toHaveValue('Retained for Retry');
    assert.equal(f.trace.stored.revision, '2');
  } finally {
    await f.context.close();
  }
});

test('an access denial during the source Save clears the editor and cancels the switch', async () => {
  const pending = Promise.withResolvers();
  const f = await fixture({
    async save(route) {
      await pending.promise;
      return failure(route, 'access_denied', 403);
    },
    readSource: route => failure(route, 'access_denied', 403),
  });
  try {
    await f.open();
    await f.note.fill('Do not show after denial');
    await f.chooser.selectOption(target);
    await expect.poll(() => f.trace.saves.length).toBe(1);
    pending.resolve();
    await expect(f.page.getByText('You no longer have access to the previous organization.', { exact: true })).toBeVisible();
    await expect(f.note).toHaveCount(0);
    await expect(myLeave(f.page)).toHaveCount(0);
    await expect(heading(f.page, source)).toHaveCount(0);
    await expect(f.page.getByRole('alertdialog')).toHaveCount(0);
    assert.deepEqual(forOrg(f.trace, target), []);
    assert.deepEqual(f.trace.contextReads, [source]);
    assert.equal(new URL(f.page.url()).pathname, '/');
  } finally {
    pending.resolve();
    await f.context.close();
  }
});

test('a denied source Save rechecks access and preserves the readable source workspace', async () => {
  const f = await fixture({
    save: route => failure(route, 'access_denied', 403),
    readSource: (route, json) => route.fulfill({ json: { ...json, editability: { status: 'read_only', reason: 'permission_missing' } } }),
  });
  try {
    await f.open();
    await f.note.fill('Locally typed before loss of manage access');
    await f.chooser.selectOption(target);
    await expect(heading(f.page, source)).toBeVisible();
    await expect(f.page.getByText('Your current permission allows reading only.', { exact: true })).toBeVisible();
    await expect(f.note).toHaveCount(0);
    await expect(f.page.getByText('You no longer have access to the previous organization.', { exact: true })).toHaveCount(0);
    assert.deepEqual(forOrg(f.trace, target), []);
    assert.deepEqual(f.trace.contextReads, [source]);
    assert.equal(new URL(f.page.url()).pathname, '/organizations/' + source);
  } finally {
    await f.context.close();
  }
});

test('a co-batched source denial takes priority over a completed Save exit', async () => {
  const f = await fixture({ denyAtSaveCompletion: true, readSource: route => failure(route, 'access_denied', 403) });
  try {
    await f.open();
    await f.note.fill('Committed input before source denial');
    await f.chooser.selectOption(target);
    await expect(f.page.getByText('You no longer have access to the previous organization.', { exact: true })).toBeVisible();
    await expect(f.note).toHaveCount(0);
    await expect(myLeave(f.page)).toHaveCount(0);
    await expect(heading(f.page, target)).toHaveCount(0);
    assert.equal(f.trace.stored.revision, '2');
    assert.deepEqual(forOrg(f.trace, target), []);
  } finally {
    await f.context.close();
  }
});

test('Switch anyway preserves a source commit whose response and lookup are lost', async () => {
  const release = Promise.withResolvers();
  const f = await fixture({
    async save(route, commit) {
      commit();
      await release.promise;
      return failure(route, 'api_unavailable', 503);
    },
    lookupSave: route => failure(route, 'api_unavailable', 503),
  });
  try {
    await f.open();
    await f.note.fill('Committed source input');
    await f.chooser.selectOption(target);
    await expect.poll(() => f.trace.saves.length).toBe(1);
    await f.note.fill('Newer unsent input');
    release.resolve();
    const confirm = f.page.getByRole('alertdialog', { name: 'Your latest changes may not be saved. Switch anyway?' });
    await expect(confirm).toBeVisible();
    assert.deepEqual(forOrg(f.trace, target), []);
    assert.deepEqual(f.trace.draftLookups, Array(3).fill(f.trace.saves[0].operation_id));
    await confirm.getByRole('button', { name: 'Switch anyway', exact: true }).click();
    await expect(heading(f.page, target)).toBeVisible();
    await f.page.getByRole('combobox', { name: 'Choose organization' }).selectOption(source);
    await f.page.getByRole('button', { name: 'Open application' }).click();
    await expect(f.note).toHaveValue('Committed source input');
    assert.equal(f.trace.stored.revision, '2');
    assert.equal(f.trace.saves.length, 1);
  } finally {
    release.resolve();
    await f.context.close();
  }
});

test('ordinary Close supersedes an in-progress switch without issuing target selection', async () => {
  const release = Promise.withResolvers();
  const f = await fixture({
    async save(route) {
      await release.promise;
      return failure(route, 'validation_failed', 422);
    },
  });
  try {
    await f.open();
    await f.note.fill('Unsaved source edit');
    await f.chooser.selectOption(target);
    await expect.poll(() => f.trace.saves.length).toBe(1);
    await f.page.keyboard.press('Escape');
    release.resolve();
    const confirm = f.page.getByRole('alertdialog', { name: 'Your latest changes may not be saved. Close anyway?' });
    await confirm.getByRole('button', { name: 'Close anyway', exact: true }).click();
    await expect(heading(f.page, source)).toBeVisible();
    await expect(myLeave(f.page)).toBeVisible();
    assert.deepEqual(forOrg(f.trace, target), []);
  } finally {
    release.resolve();
    await f.context.close();
  }
});

test('a clean draft never saves and Retry selection uses the committed target operation', async () => {
  let receipt;
  const f = await fixture({
    selectTarget: (route, targetReceipt) => {
      receipt = targetReceipt;
      return failure(route, 'service_access_denied', 403);
    },
    lookupTarget: (route, operation) => {
      assert.equal(operation, receipt.operation_id);
      return route.fulfill({ json: receipt });
    },
  });
  try {
    await f.open();
    await f.chooser.selectOption(target);
    await expect(f.page.getByRole('button', { name: 'Retry selection', exact: true })).toBeVisible();
    await expect(f.page.getByText('Organization selection could not be confirmed.', { exact: true })).toBeVisible();
    await expect(heading(f.page, target)).toHaveCount(0);
    await expect(myLeave(f.page)).toHaveCount(0);
    assert.equal(f.trace.contextReads.includes(target), false);
    await f.page.getByRole('button', { name: 'Retry selection', exact: true }).click();
    await expect(heading(f.page, target)).toBeVisible();
    assert.deepEqual(f.trace.saves, []);
    assert.deepEqual(f.trace.lookups, [{ org: target, operation: forOrg(f.trace, target)[0].operation_id }]);
    assert.equal(forOrg(f.trace, target).length, 1);
    await expect(f.page.getByRole('combobox', { name: 'Preferred language' })).toHaveValue('pt');
  } finally {
    await f.context.close();
  }
});

test('a target audit failure preserves the source draft URL and retries the same selection', async () => {
  let operation;
  const f = await fixture({
    selectTarget: (route, receipt) => {
      if (operation) {
        assert.equal(receipt.operation_id, operation);
        return route.fulfill({ json: receipt });
      }
      operation = receipt.operation_id;
      return failure(route, 'outcome_unresolved', 503);
    },
    lookupTarget: (route, candidate) => {
      assert.equal(candidate, operation);
      return route.fulfill({ status: 202, json: { status: 'unresolved', operation_id: candidate } });
    },
  });
  try {
    await f.open();
    await f.chooser.selectOption(target);
    const retry = f.page.getByRole('button', { name: 'Retry selection', exact: true });
    await expect(retry).toBeVisible();
    await expect(f.page.getByRole('button', { name: 'Stay', exact: true })).toBeVisible();
    assert.equal(new URL(f.page.url()).pathname, '/organizations/' + source + '/drafts/' + draftId);
    await expect(heading(f.page, source)).toHaveCount(0);
    await expect(heading(f.page, target)).toHaveCount(0);
    await expect(myLeave(f.page)).toHaveCount(0);
    await expect(f.note).toHaveCount(0);
    assert.equal(f.trace.contextReads.includes(target), false);

    await retry.click();
    await expect(heading(f.page, target)).toBeVisible();
    assert.equal(new URL(f.page.url()).pathname, '/organizations/' + target);
    assert.deepEqual(f.trace.lookups, [{ org: target, operation }]);
    assert.deepEqual(forOrg(f.trace, target), [{ operation_id: operation }, { operation_id: operation }]);
    assert.deepEqual(f.trace.saves, []);
    assert.deepEqual(f.trace.starts, []);
  } finally {
    await f.context.close();
  }
});

test('Stay masks both workspaces until fresh A context returns and ignores a late B receipt', async () => {
  const lookupSeen = Promise.withResolvers(), releaseLookup = Promise.withResolvers();
  const sourceSeen = Promise.withResolvers(), releaseSource = Promise.withResolvers();
  let receipt;
  const f = await fixture({
    selectTarget: (route, value) => {
      receipt = value;
      return failure(route, 'api_unavailable', 503);
    },
    async lookupTarget(route, operation) {
      assert.equal(operation, receipt.operation_id);
      lookupSeen.resolve();
      await releaseLookup.promise;
      return route.fulfill({ json: receipt });
    },
    async readSource(route, json) {
      sourceSeen.resolve();
      await releaseSource.promise;
      return route.fulfill({ json });
    },
  });
  try {
    await f.open();
    const initialSourceSelections = forOrg(f.trace, source);
    await f.chooser.selectOption(target);
    await f.page.getByRole('button', { name: 'Retry selection', exact: true }).click();
    await lookupSeen.promise;
    await f.page.getByRole('button', { name: 'Stay', exact: true }).click();
    await sourceSeen.promise;
    await expect(heading(f.page, source)).toHaveCount(0);
    await expect(heading(f.page, target)).toHaveCount(0);
    await expect(myLeave(f.page)).toHaveCount(0);
    await expect(f.note).toHaveCount(0);
    releaseLookup.resolve();
    releaseSource.resolve();
    await expect(heading(f.page, source)).toBeFocused();
    await expect(myLeave(f.page)).toBeVisible();
    await expect(heading(f.page, target)).toHaveCount(0);
    assert.deepEqual(f.trace.contextReads, [source]);
    assert.deepEqual(forOrg(f.trace, source), initialSourceSelections);
    assert.equal(new URL(f.page.url()).pathname, '/organizations/' + source);
    await f.page.getByRole('button', { name: 'Open application' }).click();
    await expect(f.note).toHaveValue('Saved source note');
  } finally {
    releaseLookup.resolve();
    releaseSource.resolve();
    await f.context.close();
  }
});

for (const sourceAllowed of [true, false]) {
  test(`target denial is distinct and fresh source access ${sourceAllowed ? 'restores' : 'blocks'} A`, async () => {
    const f = await fixture({
      selectTarget: route => failure(route, 'access_denied', 403),
      readSource: (route, json) => sourceAllowed ? route.fulfill({ json }) : failure(route, 'access_denied', 403),
    });
    try {
      await f.open();
      await f.chooser.selectOption(target);
      await expect(f.page.getByText('You do not currently have access to the selected organization.', { exact: true })).toBeVisible();
      await expect(f.page.getByRole('button', { name: 'Retry selection', exact: true })).toHaveCount(0);
      await expect(heading(f.page, target)).toHaveCount(0);
      if (sourceAllowed) {
        await expect(myLeave(f.page)).toBeVisible();
        assert.equal(new URL(f.page.url()).pathname, '/organizations/' + source);
      } else {
        await expect(f.page.getByText('You no longer have access to the previous organization.', { exact: true })).toBeVisible();
        await expect(heading(f.page, source)).toHaveCount(0);
        await expect(myLeave(f.page)).toHaveCount(0);
        assert.equal(new URL(f.page.url()).pathname, '/');
      }
      assert.deepEqual(f.trace.contextReads, [source]);
      await expect(f.note).toHaveCount(0);
    } finally {
      await f.context.close();
    }
  });
}

test('authentication failure on the fresh source read returns to sign-in instead of reporting organization loss', async () => {
  const f = await fixture({
    selectTarget: route => failure(route, 'api_unavailable', 503),
    readSource: route => failure(route, 'authentication_required', 401),
  });
  try {
    await f.open();
    await f.chooser.selectOption(target);
    await f.page.getByRole('button', { name: 'Stay', exact: true }).click();
    await expect(f.page.getByRole('button', { name: 'Sign in with Microsoft', exact: true })).toBeVisible();
    await expect(f.page.getByText('You no longer have access to the previous organization.', { exact: true })).toHaveCount(0);
    await expect(heading(f.page, source)).toHaveCount(0);
    await expect(myLeave(f.page)).toHaveCount(0);
    await expect(f.note).toHaveCount(0);
    assert.deepEqual(f.trace.contextReads, [source]);
    assert.equal(new URL(f.page.url()).pathname, '/');
  } finally {
    await f.context.close();
  }
});

for (const phase of ['source Save', 'target selection']) {
  test(`an account change during ${phase} clears the draft URL and ignores the old account response`, async () => {
    const requestSeen = Promise.withResolvers(), release = Promise.withResolvers();
    const holdingSave = phase === 'source Save';
    async function hold(route, json) {
      requestSeen.resolve();
      await release.promise;
      return route.fulfill({ json });
    }
    const f = await fixture(holdingSave ? { save: (route, commit) => hold(route, commit()) } : { selectTarget: hold });
    try {
      await f.open();
      const initialSourceSelections = forOrg(f.trace, source);
      const initialDraftReads = f.trace.draftReads.length;
      if (holdingSave) await f.note.fill('Prior account edit');
      await f.chooser.selectOption(target);
      await requestSeen.promise;
      await f.page.evaluate(() => window.dispatchEvent(new Event('test-account-change')));
      await expect.poll(() => new URL(f.page.url()).pathname).toBe('/');
      await expect(f.page.getByRole('combobox', { name: 'Choose organization' })).toHaveValue('');
      release.resolve();
      await expect(heading(f.page, source)).toHaveCount(0);
      await expect(heading(f.page, target)).toHaveCount(0);
      await expect(myLeave(f.page)).toHaveCount(0);
      await expect(f.note).toHaveCount(0);
      assert.deepEqual(f.trace.contextReads, []);
      assert.deepEqual(forOrg(f.trace, source), initialSourceSelections);
      assert.equal(f.trace.draftReads.length, initialDraftReads);
      assert.equal(forOrg(f.trace, target).length, holdingSave ? 0 : 1);
    } finally {
      release.resolve();
      await f.context.close();
    }
  });
}

test('the narrow task picker is keyboard reachable and switching one tab leaves the other source editor open', async () => {
  const f = await fixture({ viewport: { width: 360, height: 720 } });
  try {
    await f.open();
    const other = await f.context.newPage();
    await other.goto(origin + '/organizations/' + source + '/drafts/' + draftId);
    await expect(other.getByLabel('Note (optional)')).toHaveValue('Saved source note');
    await f.page.keyboard.press('Tab');
    await expect(f.editor.getByRole('button', { name: 'Back to My Leave', exact: true })).toBeFocused();
    await f.page.keyboard.press('Tab');
    await expect(f.chooser).toBeFocused();
    await f.chooser.press('End');
    await expect(heading(f.page, target)).toBeFocused();
    await expect(other.getByRole('region', { name: 'Apply for leave' }).getByRole('combobox', { name: 'Choose organization' })).toHaveValue(source);
    await expect(other.getByLabel('Note (optional)')).toHaveValue('Saved source note');
    assert.equal(new URL(other.url()).pathname, '/organizations/' + source + '/drafts/' + draftId);
    assert.deepEqual(f.trace.saves, []);
    assert.equal(forOrg(f.trace, target).length, 1);
  } finally {
    await f.context.close();
  }
});

test('the editor omits the picker for one organization and retains ordinary Close wording', async () => {
  const f = await fixture({ organizations: [organizations[0]], save: route => failure(route, 'validation_failed', 422) });
  try {
    await f.open();
    await expect(f.chooser).toHaveCount(0);
    await expect(f.editor.getByText('Source organization', { exact: true })).toBeVisible();
    await f.note.fill('Unsaved input');
    await f.page.keyboard.press('Escape');
    const confirm = f.page.getByRole('alertdialog', { name: 'Your latest changes may not be saved. Close anyway?' });
    await confirm.getByRole('button', { name: 'Close anyway', exact: true }).click();
    await expect(myLeave(f.page)).toBeVisible();
    assert.equal(f.trace.stored.input.note, 'Saved source note');
    assert.deepEqual(forOrg(f.trace, target), []);
  } finally {
    await f.context.close();
  }
});
