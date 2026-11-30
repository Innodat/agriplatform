/** Native E1-D3 consumer. All business requests and fault witnesses are clone-scoped. */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { chromium, expect } from '@playwright/test';

const fixture = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const [source, target] = fixture.orgs;
const [sourceName, targetName] = fixture.names;
const path = org => '/organizations/' + org;
const api = org => '/api/v1' + path(org);
const checks = [];
const noteHash = note => createHash('sha256').update(note).digest('hex');
const commit = 'A input acknowledged before organization selection';
const next = 'A input typed while the first save was in flight';
const fail = 'A input that failed before commit';
const lost = 'A input committed before response loss';

const browserServer = await chromium.launchServer({ headless: true, host: '127.0.0.1', executablePath: fixture.browser_executable });
const browserProcess = browserServer.process();
writeFileSync(fixture.browser_pid, String(browserProcess.pid) + '\n', { flag: 'wx', mode: 0o600 });
const closeBrowser = () => browserServer.close();
for (const signal of ['SIGTERM', 'SIGINT']) process.once(signal, () => void closeBrowser().catch(() => {}));
const browser = await chromium.connect(browserServer.wsEndpoint());
function publish(status, failedAt) {
  writeFileSync(fixture.result, JSON.stringify({ status, checks, failed_at: failedAt, browser: browser.version() }, null, 2) + '\n', { mode: 0o600 });
}
async function control(action, arm, org, fields = {}) {
  const response = await fetch(fixture.control, {
    method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Fixture-Key': fixture.control_key },
    body: JSON.stringify({ action, arm, org, ...fields }), signal: AbortSignal.timeout(8000),
  });
  assert.equal(response.status, 200, 'clone witness ' + action);
  return response.json();
}
async function bootstrap(page, origin, subject) {
  await page.goto(origin + '/');
  await expect(page.getByRole('button', { name: 'Sign in with Microsoft', exact: true })).toBeVisible();
  const account = await page.evaluate(async ({ auth, key, email, password }) => {
    const sessionModule = await (await fetch('/src/leave-session.ts')).text();
    const sdkPath = sessionModule.match(/from\s*["']([^"']*supabase[^"']*)["']/)?.[1];
    if (!sdkPath) throw Error('SDK module missing');
    const { createClient } = await import(sdkPath);
    const sdk = createClient(auth, key, { auth: {
      storageKey: 'leave-auth-v1', flowType: 'pkce', detectSessionInUrl: false, persistSession: true, autoRefreshToken: false,
    } });
    const result = await sdk.auth.signInWithPassword({ email, password });
    await sdk.auth.stopAutoRefresh();
    return result.data.user?.id;
  }, { auth: fixture.auth_url, key: fixture.anon_key, email: subject.email, password: subject.password });
  assert.equal(account, subject.account);
  await page.reload();
  await expect(page.getByRole('button', { name: 'Sign out', exact: true })).toBeVisible();
}

let failedAt;
try {
  for (const [arm, origin] of fixture.origins.entries()) {
    const context = await browser.newContext({ viewport: arm ? { width: 390, height: 844 } : { width: 1280, height: 850 } });
    const page = await context.newPage();
    const track = name => { checks.push(arm + '-' + name); publish('incomplete', failedAt); };
    const observe = (org, operation) => control('observe', arm, org, operation ? { operation } : {});
    const configure = (org, enabled) => control('configure', arm, org, { enabled });
    const errorNames = [];
    page.on('pageerror', () => errorNames.push('browser-page-error'));
    await context.route('**/*', async route => {
      const url = new URL(route.request().url());
      if (![origin, fixture.auth_url, fixture.directory].includes(url.origin)) {
        errorNames.push('foreign-http-request');
        return route.abort();
      }
      return route.continue();
    });
    const picker = page.getByRole('combobox', { name: 'Choose organization' });
    const task = page.locator('.task-surface');
    const chooser = task.getByRole('combobox', { name: 'Choose organization' });
    const note = task.getByLabel('Note (optional)');
    const stay = page.getByRole('button', { name: 'Stay', exact: true });
    const retrySelection = page.getByRole('button', { name: 'Retry selection', exact: true });
    const switchAnyway = page.getByRole('button', { name: 'Switch anyway', exact: true });
    const targetSelections = [];
    const sourceSaves = [];
    let authorization;
    page.on('request', request => {
      const route = new URL(request.url());
      if (route.pathname === api(target) + '/context/selection' && request.method() === 'POST') {
        const command = request.postDataJSON();
        targetSelections.push(command);
      }
      if (route.pathname.startsWith(api(source) + '/drafts/') && route.pathname.endsWith('/input') && request.method() === 'PUT') {
        sourceSaves.push(request.postDataJSON());
      }
    });
    async function workspace(org, name) {
      await expect(page.getByRole('heading', { name, exact: true })).toBeVisible({ timeout: 20000 });
      await expect(page.getByRole('heading', { name: 'My Leave', exact: true })).toBeVisible({ timeout: 20000 });
      assert.equal(new URL(page.url()).pathname, path(org));
    }
    async function reopenSource(expected) {
      await picker.selectOption(source);
      await workspace(source, sourceName);
      await page.getByRole('button', { name: 'Open application', exact: true }).click();
      await expect(note).toHaveValue(expected, { timeout: 20000 });
    }

    try {
      failedAt = 'bootstrap:' + arm;
      await bootstrap(page, origin, fixture.subjects[arm]);
      await picker.selectOption(source);
      await workspace(source, sourceName);
      await page.getByRole('button', { name: 'Apply for leave', exact: true }).click();
      await expect(note).toBeVisible({ timeout: 20000 });
      const draft = (await observe(source)).draft;
      assert.ok(draft?.id);
      const inputRoute = origin + api(source) + '/drafts/' + draft.id + '/input';
      const targetRoute = origin + api(target) + '/context/selection';
      const tab = await context.newPage();
      await tab.goto(origin + path(source));
      await expect(tab.getByRole('heading', { name: sourceName, exact: true })).toBeVisible({ timeout: 20000 });

      failedAt = 'held-source-commit:' + arm;
      const acknowledgements = [Promise.withResolvers(), Promise.withResolvers()];
      const heldSaves = [Promise.withResolvers(), Promise.withResolvers()];
      let holdIndex = 0;
      const holdSave = async route => {
        const index = holdIndex++;
        if (index >= acknowledgements.length) return route.continue();
        try {
          authorization = await route.request().headerValue('authorization');
          const response = await route.fetch({ timeout: 15000, maxRedirects: 0 });
          const command = route.request().postDataJSON();
          assert.equal(response.status(), 200);
          acknowledgements[index].resolve({ operation: command.operation_id, receipt: await response.json() });
          await heldSaves[index].promise;
          await route.fulfill({ response });
        } catch (error) {
          acknowledgements[index].reject(error);
          await route.abort().catch(() => {});
        }
      };
      const waitForAck = index => Promise.race([
        acknowledgements[index].promise,
        page.waitForTimeout(18000).then(() => { throw Error('Held source Save did not reach the clone'); }),
      ]);
      await page.route(inputRoute, holdSave);
      try {
        await note.fill(commit);
        await chooser.focus();
        await expect(chooser).toBeFocused();
        await page.keyboard.press('ArrowDown');
        await page.keyboard.press('Enter');
        const ack = await waitForAck(0);
        assert.equal(targetSelections.length, 0);
        const row = await observe(source, ack.operation);
        assert.equal(row.save_revision, ack.receipt.result.revision);
        assert.equal(row.draft.note_sha256, noteHash(commit));
        await note.fill(next);
        heldSaves[0].resolve();
        const latest = await waitForAck(1);
        assert.equal(targetSelections.length, 0);
        const latestRow = await observe(source, latest.operation);
        assert.equal(latestRow.save_revision, latest.receipt.result.revision);
        assert.equal(latestRow.draft.note_sha256, noteHash(next));
      } finally {
        heldSaves.forEach(save => save.resolve());
      }
      await workspace(target, targetName);
      await page.unroute(inputRoute, holdSave);
      await expect(note).toHaveCount(0);
      await expect(page.getByRole('button', { name: 'Open application', exact: true })).toHaveCount(0);
      assert.equal(targetSelections.length, 1);
      assert.deepEqual(Object.keys(targetSelections[0]), ['operation_id']);
      assert.equal(sourceSaves.length, 2);
      assert.equal(sourceSaves[1].input.note, next);
      assert.equal((await observe(source, sourceSaves[1].operation_id)).draft.note_sha256, noteHash(next));
      assert.ok((await observe(target, targetSelections[0].operation_id)).selection_event);
      assert.equal((await observe(target)).draft, null);
      assert.equal(new URL(tab.url()).pathname, path(source));
      await expect(tab.getByRole('heading', { name: sourceName, exact: true })).toBeVisible();
      await tab.close();

      assert.ok(authorization);
      const headers = { Authorization: authorization };
      const forbidden = await page.request.get(origin + api(target) + '/drafts/' + draft.id, { headers });
      assert.equal(forbidden.status(), 404);
      assert.ok(!(await forbidden.text()).includes(next));
      const foreignOutcome = await page.request.get(origin + api(target) + '/operations/' + sourceSaves[1].operation_id, { headers });
      assert.equal(foreignOutcome.status(), 200);
      assert.deepEqual(await foreignOutcome.json(), { operation_id: sourceSaves[1].operation_id, status: 'unresolved' });
      assert.equal((await observe(target, sourceSaves[1].operation_id)).save_revision, null);
      const storage = await page.evaluate(() => Object.values(localStorage).concat(Object.values(sessionStorage)).join('\n'));
      assert.ok(!storage.includes(next) && !storage.includes(draft.id));
      track('source-save-commit-and-newer-typing-before-target-only-audited-entry-tab-and-storage-isolation');

      failedAt = 'source-precommit-fault:' + arm;
      await reopenSource(next);
      const beforeFailure = await observe(source);
      const saveCount = sourceSaves.length;
      const selectCount = targetSelections.length;
      const saveFault = { kind: 'save', identifier: draft.id };
      await control('install', arm, source, saveFault);
      try {
        await note.fill(fail);
        await chooser.focus();
        await chooser.selectOption(target);
        await expect(switchAnyway).toBeVisible({ timeout: 30000 });
        assert.equal(targetSelections.length, selectCount);
        assert.ok(sourceSaves.length > saveCount);
        const failure = await observe(source, sourceSaves[saveCount].operation_id);
        assert.deepEqual(failure.draft, beforeFailure.draft);
        assert.equal(failure.save_revision, null);
        await stay.click();
        await expect(note).toHaveValue(fail);
        await expect(chooser).toBeFocused();
        await expect(task.getByText('Changes not saved', { exact: true })).toBeVisible();
        await expect(task.getByRole('button', { name: 'Retry', exact: true })).toBeEnabled();
        await chooser.selectOption(target);
        await expect(switchAnyway).toBeVisible();
        await switchAnyway.click();
        await workspace(target, targetName);
      } finally {
        await control('remove', arm, source, saveFault);
      }
      assert.equal((await observe(source)).draft.note_sha256, noteHash(next));
      assert.equal((await observe(target)).draft, null);
      track('real-precommit-save-fault-Stay-and-inline-Retry-then-Switch-anyway-preserves-server-draft');

      failedAt = 'source-commit-response-loss:' + arm;
      await reopenSource(next);
      const blockedLookup = origin + api(source) + '/operations/*';
      const blockOutcome = route => route.fulfill({ status: 503, json: { error_id: 'dependency_unavailable', error: 'Request could not be completed', details: {} } });
      let lostOperation;
      await page.route(blockedLookup, blockOutcome);
      await page.route(inputRoute, async route => {
        const response = await route.fetch({ timeout: 15000, maxRedirects: 0 });
        assert.equal(response.status(), 200);
        lostOperation = route.request().postDataJSON().operation_id;
        await route.abort();
      }, { times: 1 });
      await note.fill(lost);
      const targetsBeforeLoss = targetSelections.length;
      await chooser.selectOption(target);
      await expect(switchAnyway).toBeVisible({ timeout: 30000 });
      assert.equal(targetSelections.length, targetsBeforeLoss);
      const committed = await observe(source, lostOperation);
      assert.equal(committed.save_revision, committed.draft.revision);
      assert.equal(committed.draft.note_sha256, noteHash(lost));
      await stay.click();
      await expect(note).toHaveValue(lost);
      await page.unroute(blockedLookup, blockOutcome);
      const writesBeforeRetry = sourceSaves.length;
      await task.getByRole('button', { name: 'Retry', exact: true }).click();
      await expect(task.getByText('Draft saved', { exact: true })).toBeVisible({ timeout: 20000 });
      assert.equal(sourceSaves.length, writesBeforeRetry);
      assert.equal(targetSelections.length, targetsBeforeLoss);
      track('real-commit-lost-client-acknowledgement-and-same-operation-recovery-without-late-switch');

      failedAt = 'target-audit-fault:' + arm;
      let rejectedOperation;
      const auditFault = async route => {
        rejectedOperation = route.request().postDataJSON().operation_id;
        const fault = { kind: 'selection', identifier: rejectedOperation };
        await control('install', arm, target, fault);
        let response;
        try {
          response = await route.fetch({ timeout: 15000, maxRedirects: 0 });
          assert.equal(response.status(), 503);
          assert.equal((await observe(target, rejectedOperation)).selection_event, null);
        } finally {
          await control('remove', arm, target, fault);
        }
        await route.fulfill({ response });
      };
      await page.route(targetRoute, auditFault, { times: 1 });
      const beforeClean = sourceSaves.length;
      const beforeAuditFault = targetSelections.length;
      await chooser.selectOption(target);
      await expect(retrySelection).toBeVisible({ timeout: 20000 });
      await expect(stay).toBeVisible();
      assert.equal(new URL(page.url()).pathname, path(source) + '/drafts/' + draft.id);
      await expect(page.getByRole('heading', { name: sourceName, exact: true })).toHaveCount(0);
      await expect(page.getByRole('heading', { name: targetName, exact: true })).toHaveCount(0);
      await expect(page.getByRole('heading', { name: 'My Leave', exact: true })).toHaveCount(0);
      await expect(note).toHaveCount(0);
      await retrySelection.click();
      await workspace(target, targetName);
      const selectionCommand = { operation_id: rejectedOperation };
      assert.deepEqual(targetSelections.slice(beforeAuditFault), [selectionCommand, selectionCommand]);
      assert.ok((await observe(target, rejectedOperation)).selection_event);
      assert.equal((await observe(target)).draft, null);
      assert.equal(sourceSaves.length, beforeClean);
      track('clean-source-no-save-and-real-target-audit-failure-with-same-selection-operation-retry');

      failedAt = 'target-denied:' + arm;
      await reopenSource(lost);
      await configure(target, false);
      try {
        await chooser.selectOption(target);
        await expect(page.getByRole('alert').getByText('You do not currently have access to the selected organization.')).toBeVisible({ timeout: 20000 });
        await expect(page.getByRole('heading', { name: sourceName, exact: true })).toBeVisible({ timeout: 20000 });
        await expect(page.getByRole('heading', { name: 'My Leave', exact: true })).toBeVisible({ timeout: 20000 });
        await expect(page.getByRole('heading', { name: targetName, exact: true })).toHaveCount(0);
        assert.equal((await observe(target, targetSelections.at(-1).operation_id)).selection_event, null);
      } finally {
        await configure(target, true);
      }
      assert.equal((await observe(source)).draft.note_sha256, noteHash(lost));
      track('target-access-denial-rechecks-authorized-source-and-preserves-saved-draft');

      failedAt = 'source-access-lost-with-late-target:' + arm;
      await page.reload();
      await workspace(source, sourceName);
      await page.getByRole('button', { name: 'Open application', exact: true }).click();
      await expect(note).toHaveValue(lost, { timeout: 20000 });
      const targetAck = Promise.withResolvers();
      const release = Promise.withResolvers();
      const targetSettled = Promise.withResolvers();
      await page.route(targetRoute, async route => {
        try {
          const response = await route.fetch({ timeout: 15000, maxRedirects: 0 });
          assert.equal(response.status(), 200);
          targetAck.resolve(route.request().postDataJSON().operation_id);
          await release.promise;
          await route.fulfill({ response }).catch(() => {});
        } catch (error) {
          targetAck.reject(error);
          await route.abort().catch(() => {});
        } finally {
          targetSettled.resolve();
        }
      }, { times: 1 });
      await chooser.selectOption(target);
      try {
        const operation = await Promise.race([targetAck.promise, page.waitForTimeout(18000).then(() => { throw Error('Held target selection did not reach the clone'); })]);
        await configure(source, false);
        try {
          await stay.click();
          await expect(page.getByRole('alert').getByText('You no longer have access to the previous organization.')).toBeVisible({ timeout: 20000 });
          await expect(page.getByRole('heading', { name: sourceName, exact: true })).toHaveCount(0);
          await expect(page.getByRole('heading', { name: 'My Leave', exact: true })).toHaveCount(0);
          assert.equal(new URL(page.url()).pathname, '/');
          release.resolve();
          await targetSettled.promise;
          await expect(page.getByRole('heading', { name: targetName, exact: true })).toHaveCount(0);
          assert.ok((await observe(target, operation)).selection_event);
        } finally {
          await configure(source, true);
        }
      } finally {
        release.resolve();
      }
      assert.deepEqual(errorNames, []);
      track('revoked-source-safe-destination-and-abandoned-target-commit-does-not-navigate');
    } finally {
      await context.close();
    }
  }
  publish('passed');
} catch (error) {
  publish('failed', failedAt);
  throw error;
} finally {
  await closeBrowser();
}
