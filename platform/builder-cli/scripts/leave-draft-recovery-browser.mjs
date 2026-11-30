/** Real local Leave owners and SDK. Only the Microsoft authorize/exchange ports are controlled. */
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { chromium, expect } from '@playwright/test';

const fixture = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const orgPath = '/organizations/' + fixture.org;
const api = '/api/v1' + orgPath;
const checks = [], observations = [], selections = [], attempts = [], outcomeLookups = [];
let checkpoint;
const browserServer = await chromium.launchServer({
  headless: true, host: '127.0.0.1', executablePath: fixture.browser_executable,
});
writeFileSync(fixture.browser_pid, String(browserServer.process().pid) + '\n', { flag: 'wx', mode: 0o600 });
for (const signal of ['SIGTERM', 'SIGINT']) {
  process.once(signal, () => void browserServer.close().catch(() => {}));
}

function publish(status) {
  writeFileSync(fixture.result, JSON.stringify({
    status, checks, observations, selections, attempts, outcomeLookups, checkpoint,
  }, null, 2) + '\n', { mode: 0o600 });
}

async function providerSession(subject) {
  const response = await fetch(fixture.auth_url + '/auth/v1/token?grant_type=password', {
    method: 'POST', redirect: 'error', signal: AbortSignal.timeout(6000),
    headers: { apikey: fixture.anon_key, 'Content-Type': 'application/json' },
    body: JSON.stringify({ email: subject.email, password: subject.password }),
  });
  assert.equal(response.status, 200, 'Synthetic provider sign-in failed');
  const session = await response.json();
  assert.equal(session.user.id, subject.account);
  return session;
}

async function revoke(arm, session) {
  const jwt = JSON.parse(Buffer.from(session.access_token.split('.')[1], 'base64url').toString());
  const response = await fetch(fixture.control, {
    method: 'POST', redirect: 'error', signal: AbortSignal.timeout(6000),
    headers: { 'X-Fixture-Key': fixture.control_key, 'Content-Type': 'application/json' },
    body: JSON.stringify({ arm, session: jwt.session_id }),
  });
  assert.equal(response.status, 204, 'Scoped clone session revocation failed');
}

async function exercise(browser, arm, origin) {
  const context = await browser.newContext({ viewport: arm ? { width: 390, height: 844 } : { width: 1280, height: 850 } });
  const subject = fixture.subjects[arm];
  let exchangeSubject = subject, restoredSession, challenge, exchanges = 0, refreshes = 0;
  let interceptCommittedSave = false, committed, draftPath;
  const reads = [], errors = [];
  const committedSave = Promise.withResolvers(), allowRevocation = Promise.withResolvers();
  void committedSave.promise.catch(() => {});

  try {
    await context.route('**/*', route => {
      if ([origin, fixture.auth_url, fixture.directory].includes(new URL(route.request().url()).origin)) return route.continue();
      errors.push('foreign-http-request');
      return route.abort();
    });
    await context.route(fixture.auth_url + '/auth/v1/**', async route => {
      const url = new URL(route.request().url());
      if (url.pathname.endsWith('/authorize')) {
        assert.equal(url.searchParams.get('provider'), 'azure');
        assert.equal(url.searchParams.get('redirect_to'), origin + '/auth/callback');
        assert.equal(url.searchParams.get('code_challenge_method'), 's256');
        challenge = url.searchParams.get('code_challenge');
        return route.fulfill({ contentType: 'text/html', body: '<p>Controlled Microsoft provider</p>' });
      }
      if (url.searchParams.get('grant_type') === 'refresh_token') {
        refreshes++;
        return route.continue();
      }
      if (url.searchParams.get('grant_type') === 'pkce') {
        const body = route.request().postDataJSON();
        assert.ok(challenge);
        assert.equal(createHash('sha256').update(body.code_verifier).digest('base64url'), challenge);
        assert.equal(body.auth_code, 'synthetic-return-' + arm + '-' + exchanges);
        exchanges++;
        restoredSession = await providerSession(exchangeSubject);
        return route.fulfill({ json: restoredSession, headers: { 'Access-Control-Allow-Origin': origin } });
      }
      return route.continue();
    });
    await context.route(origin + '/api/v1/**', async route => {
      const request = route.request(), path = new URL(request.url()).pathname;
      if (path.endsWith('/editor')) reads.push(path);
      if (request.method() === 'GET' && path.startsWith(api + '/operations/')) {
        const response = await route.fetch({ timeout: 10000, maxRedirects: 0 });
        outcomeLookups.push({ arm, operation_id: path.split('/').at(-1), status: response.status() });
        publish('incomplete');
        return route.fulfill({ response });
      }
      const select = request.method() === 'POST' && path.endsWith('/context/selection');
      const write = request.method() !== 'GET' && (path.includes('/draft/') || path.includes('/drafts/'));
      if (!select && !write) return route.continue();
      const input = request.postDataJSON();
      const attempt = { arm, operation_id: input.operation_id, path, guard: input.expected_revision };
      attempts.push(attempt);
      const hold = interceptCommittedSave && request.method() === 'PUT' && path.endsWith('/input');
      if (hold) interceptCommittedSave = false;
      try {
        const response = await route.fetch({ timeout: 13000, maxRedirects: 0 });
        attempt.status = response.status();
        if (response.ok()) {
          const body = await response.json();
          assert.equal(body.status, 'committed');
          if (select) selections.push({ arm, operation_id: body.operation_id, event_id: body.result.event_id });
          else observations.push({ arm, outcome: { operation_id: body.operation_id, status: body.status, result: body.result } });
          if (hold) {
            committed = body;
            committedSave.resolve();
            await allowRevocation.promise;
          }
        } else if (hold) {
          throw Error('expected original save to commit');
        }
        publish('incomplete');
        if (hold) return route.abort('failed');
        return route.fulfill({ response });
      } catch (error) {
        errors.push('owner-http-fixture-error');
        if (hold) committedSave.reject(error);
        await route.abort().catch(() => {});
      }
    });
    const page = await context.newPage();
    page.on('pageerror', () => errors.push('page-runtime-error'));
    const signIn = page.getByRole('button', { name: 'Sign in with Microsoft', exact: true });
    const note = page.getByLabel('Note (optional)');
    const choose = page.getByRole('combobox', { name: 'Choose organization', exact: true });
    async function signInRequired(previousRefreshes) {
      await expect(page.getByText(/sign in again to continue/i)).toBeVisible({ timeout: 15000 });
      await expect(signIn).toBeVisible();
      await expect(note).toHaveCount(0);
      assert.ok(refreshes > previousRefreshes, 'SDK renewal must come before interactive sign-in');
    }
    async function interact() {
      await signIn.click();
      await expect(page.getByText('Controlled Microsoft provider')).toBeVisible();
      await page.goto(origin + '/auth/callback?code=synthetic-return-' + arm + '-' + exchanges);
    }

    checkpoint = arm + ':signed-out-startup';
    publish('incomplete');
    await page.goto(origin);
    await expect(signIn).toBeVisible();
    const initial = await providerSession(subject);
    const session = { ...initial, expires_at: Math.floor(Date.now() / 1000) + initial.expires_in };
    await page.evaluate(value => localStorage.setItem('leave-auth-v1', JSON.stringify(value)), session);
    await page.reload();
    await choose.selectOption(fixture.org);
    await page.getByRole('button', { name: 'Apply for leave', exact: true }).click();
    await expect(note).toHaveValue('', { timeout: 15000 });
    draftPath = new URL(page.url()).pathname;
    assert.equal(draftPath, orgPath + '/drafts/' + observations.at(-1).outcome.result.draft_id);
    assert.equal(selections.length, arm * 2 + 1);

    checkpoint = arm + ':expired-after-commit-with-unsent-edit';
    interceptCommittedSave = true;
    const savedNote = 'Synthetic saved recovery value ' + arm;
    await note.fill(savedNote);
    const saveTimeout = AbortSignal.timeout(15000);
    await Promise.race([committedSave.promise, new Promise((_, reject) => {
      saveTimeout.addEventListener('abort', () => reject(Error('native save commit unobserved')), { once: true });
    })]);
    await note.fill('Synthetic unsent recovery value ' + arm);
    const before = refreshes;
    await revoke(arm, initial);
    allowRevocation.resolve();
    await signInRequired(before);
    assert.deepEqual(outcomeLookups.filter(row => row.arm === arm), [
      { arm, operation_id: committed.operation_id, status: 401 },
    ]);
    const priorAttempts = attempts.filter(row => row.arm === arm).length;
    const priorReads = reads.length;
    checkpoint = arm + ':same-account-callback';
    await interact();
    await expect(note).toHaveValue(savedNote, { timeout: 15000 });
    await expect(page.getByText(/saved .*restor|restor.*saved/i)).toBeVisible();
    await expect(page).toHaveURL(origin + draftPath);
    assert.equal(await page.evaluate(() => sessionStorage.getItem('leave.oauth.v1')), null);
    assert.ok(reads.length > priorReads, 'Callback must read the saved draft again');
    await new Promise(resolve => setTimeout(resolve, 1200));
    assert.equal(attempts.filter(row => row.arm === arm).length, priorAttempts + 1, 'Only audited selection may run during return');
    assert.equal(selections.filter(row => row.arm === arm).length, 2);
    checks.push(arm + '-same-account-saved-return');
    publish('incomplete');

    checkpoint = arm + ':post-return-original-revision-guard';
    const postReturnNote = 'Synthetic explicit edit after return ' + arm;
    await note.fill(postReturnNote);
    await expect.poll(() => observations.filter(row => row.arm === arm).length, { timeout: 15000 }).toBe(3);
    const accepted = attempts.filter(row => row.arm === arm && row.path.endsWith('/input'));
    assert.equal(accepted.length, 2);
    assert.equal(accepted[1].guard, committed.result.revision);
    await expect(page.getByText('Draft saved', { exact: true })).toBeVisible();
    checks.push(arm + '-fresh-revision-after-return');
    publish('incomplete');

    checkpoint = arm + ':different-account-callback';
    const refreshesBeforeReplace = refreshes;
    await revoke(arm, restoredSession);
    await note.fill('Synthetic denied edit before account change ' + arm);
    await signInRequired(refreshesBeforeReplace);
    assert.equal(attempts.filter(row => row.arm === arm).at(-1).status, 401);
    const readsBeforeReplace = reads.length, requestsBeforeReplace = attempts.length;
    exchangeSubject = fixture.subjects[1 - arm];
    await interact();
    await expect(choose).toHaveValue('');
    await expect(note).toHaveCount(0);
    await expect(page).toHaveURL(origin + '/');
    assert.equal(reads.length, readsBeforeReplace);
    assert.equal(attempts.length, requestsBeforeReplace);
    assert.equal(exchanges, 2);
    assert.deepEqual(errors, []);
    checks.push(arm + '-different-account-safe-return');
    publish('incomplete');
  } finally {
    allowRevocation.resolve();
    await context.close();
  }
}

try {
  const browser = await chromium.connect(browserServer.wsEndpoint());
  for (const [arm, origin] of fixture.origins.entries()) await exercise(browser, arm, origin);
  await browser.close();
  publish('passed');
} finally {
  await browserServer.close();
}
