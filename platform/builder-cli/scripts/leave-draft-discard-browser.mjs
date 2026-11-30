/** Consuming E1-D4 browser checks over the isolated Auth and Leave owners. */
import assert from 'node:assert/strict';
import { readFileSync, writeFileSync } from 'node:fs';
import { chromium, expect } from '@playwright/test';

const fixture = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const path = '/organizations/' + fixture.org;
const api = '/api/v1' + path;
const checks = [];
const observations = [];
const attempts = [];
let checkpoint;

const browserServer = await chromium.launchServer({ headless: true, host: '127.0.0.1', executablePath: fixture.browser_executable });
writeFileSync(fixture.browser_pid, String(browserServer.process().pid) + '\n', { flag: 'wx', mode: 0o600 });
for (const signal of ['SIGTERM', 'SIGINT']) process.once(signal, () => void browserServer.close().catch(() => {}));

function publish(status, browser) {
  writeFileSync(fixture.result, JSON.stringify({ status, checks, attempts, observations, checkpoint, browser }, null, 2) + '\n', { mode: 0o600 });
}

async function bootstrap(page, origin, subject) {
  await page.goto(origin + '/');
  await expect(page.getByRole('button', { name: 'Sign in with Microsoft', exact: true })).toBeVisible();
  const account = await page.evaluate(async ({ auth, key, email, password }) => {
    const session = await (await fetch('/src/leave-session.ts')).text();
    const sdkPath = session.match(/from\s*["']([^"']*supabase[^"']*)["']/)?.[1];
    if (!sdkPath) throw new Error('SDK module missing');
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
  await page.getByRole('combobox', { name: 'Choose organization' }).selectOption(fixture.org);
  await expect(page.getByRole('heading', { name: 'My Leave', exact: true })).toBeVisible({ timeout: 15000 });
}

function bounded(promise, message) {
  const timeout = AbortSignal.timeout(15000);
  return Promise.race([promise, new Promise((_, reject) => {
    timeout.addEventListener('abort', () => reject(new Error(message)), { once: true });
  })]);
}

async function exercise(browser, arm, origin) {
  const context = await browser.newContext({ viewport: arm ? { width: 390, height: 844 } : { width: 1280, height: 850 } });
  const page = await context.newPage();
  const pageErrors = [];
  page.on('pageerror', () => pageErrors.push('page-error'));
  await context.route('**/*', async route => {
    if (![origin, fixture.auth_url, fixture.directory].includes(new URL(route.request().url()).origin)) {
      pageErrors.push('foreign-http-request');
      return route.abort();
    }
    return route.continue();
  });
  const requests = [];
  page.on('request', request => {
    const url = new URL(request.url());
    if (!url.pathname.startsWith(api)) return;
    const method = request.method();
    requests.push({ path: url.pathname, method });
    if ((url.pathname.endsWith('/input') && method === 'PUT') ||
        ((url.pathname.endsWith('/discard') || url.pathname.endsWith('/draft/start')) && method === 'POST')) {
      const command = request.postDataJSON();
      attempts.push({ arm, operation_id: command.operation_id, path: url.pathname, method,
        guard: command.expected_revision ?? command.expected_scope_generation });
      publish('incomplete', browser.version());
    }
  });

  function observe(body) {
    const { command, disposition, draft_id, revision, scope_generation } = body.result;
    observations.push({ arm, outcome: { operation_id: body.operation_id, status: body.status,
      result: { command, disposition, draft_id, revision, scope_generation } } });
    publish('incomplete', browser.version());
  }

  async function apply() {
    const response = page.waitForResponse(result => new URL(result.url()).pathname === api + '/me/draft/start' && result.request().method() === 'POST');
    await page.getByRole('button', { name: 'Apply for leave', exact: true }).click();
    const started = await response;
    assert.equal(started.status(), 200);
    const body = await started.json();
    observe(body);
    await expect(page.getByLabel('Note (optional)')).toHaveValue('', { timeout: 15000 });
    assert.equal(new URL(page.url()).pathname, path + '/drafts/' + body.result.draft_id);
    return body;
  }

  const saveSeen = Promise.withResolvers();
  const releaseSave = Promise.withResolvers();
  const discardSeen = Promise.withResolvers();
  void saveSeen.promise.catch(() => {});
  void discardSeen.promise.catch(() => {});
  try {
    checkpoint = arm + ':startup';
    await bootstrap(page, origin, fixture.subjects[arm]);
    const started = await apply();
    const target = api + '/drafts/' + started.result.draft_id;
    const note = page.getByLabel('Note (optional)');
    const opener = page.getByRole('button', { name: 'Discard draft', exact: true });
    const prompt = page.getByRole('alertdialog', { name: 'Discard draft?', exact: true });

    checkpoint = arm + ':held-save-before-confirmation';
    await page.route(origin + target + '/input', async route => {
      try {
        const response = await route.fetch({ timeout: 13000, maxRedirects: 0 });
        assert.equal(response.status(), 200);
        const receipt = await response.json();
        observe(receipt);
        saveSeen.resolve(receipt);
        await releaseSave.promise;
      } catch (error) {
        saveSeen.reject(error);
      } finally {
        await route.abort().catch(() => {});
      }
    }, { times: 1 });
    await page.route(origin + target + '/discard', async route => {
      try {
        const response = await route.fetch({ timeout: 13000, maxRedirects: 0 });
        assert.equal(response.status(), 200);
        const receipt = await response.json();
        observe(receipt);
        discardSeen.resolve({ receipt, command: route.request().postDataJSON() });
      } catch (error) {
        discardSeen.reject(error);
      } finally {
        await route.abort().catch(() => {});
      }
    }, { times: 1 });
    const syntheticNote = 'Synthetic input before whole-draft deletion';
    await note.fill(syntheticNote);
    const save = await bounded(saveSeen.promise, 'Save did not commit');

    checkpoint = arm + ':cancel';
    await opener.focus();
    await page.keyboard.press('Enter');
    await expect(prompt).toContainText('saved draft');
    await expect(prompt.getByRole('button', { name: 'Cancel', exact: true })).toBeFocused();
    await prompt.getByRole('button', { name: 'Cancel', exact: true }).click();
    await expect(opener).toBeFocused();
    await expect(note).toHaveValue(syntheticNote);
    assert.equal(requests.filter(request => request.path === target + '/discard').length, 0);
    checks.push(arm + '-deliberate-confirmation-and-cancel');
    publish('incomplete', browser.version());

    checkpoint = arm + ':lost-save-and-discard-acknowledgements';
    await opener.click();
    await prompt.getByRole('button', { name: 'Discard draft', exact: true }).click();
    assert.equal(requests.filter(request => request.path === target + '/discard').length, 0);
    releaseSave.resolve();
    const { receipt, command } = await bounded(discardSeen.promise, 'Discard did not commit');
    assert.equal(command.expected_revision, save.result.revision);
    await expect(page.getByRole('button', { name: 'Apply for leave', exact: true })).toBeVisible({ timeout: 18000 });
    await expect(page.getByText('You have an unfinished application.')).toHaveCount(0);
    assert.equal(new URL(page.url()).pathname, path);
    assert.equal(requests.filter(request => request.path === target + '/input').length, 1);
    assert.equal(requests.filter(request => request.path === target + '/discard').length, 1);
    for (const operation of [save.operation_id, receipt.operation_id]) {
      assert.ok(requests.some(request => request.path === api + '/operations/' + operation && request.method === 'GET'));
    }
    checks.push(arm + '-pending-save-and-discard-recovered-from-durable-receipts');
    publish('incomplete', browser.version());

    checkpoint = arm + ':explicit-fresh-start';
    assert.equal(requests.filter(request => request.path === api + '/me/draft/start').length, 1);
    const replacement = await apply();
    assert.notEqual(replacement.result.draft_id, started.result.draft_id);
    assert.equal(replacement.result.scope_generation, receipt.result.scope_generation);
    assert.equal(replacement.result.disposition, 'created');
    assert.deepEqual(pageErrors, []);
    checks.push(arm + '-explicit-apply-opened-replacement-without-old-input');
    publish('incomplete', browser.version());
  } finally {
    releaseSave.resolve();
    await context.close();
  }
}

let browser;
try {
  browser = await chromium.connect(browserServer.wsEndpoint());
  for (const [arm, origin] of fixture.origins.entries()) await exercise(browser, arm, origin);
  publish('passed', browser.version());
} catch (error) {
  publish('failed', browser?.version());
  throw error;
} finally {
  await browserServer.close();
}
