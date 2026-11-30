import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, symlinkSync, truncateSync, writeFileSync} from 'node:fs';
import {tmpdir} from 'node:os';
import {extname, join} from 'node:path';
import {fileURLToPath} from 'node:url';
import {chromium} from '@playwright/test';
import {inventory} from '../scripts/build-production.mjs';

const app = 'https://kdg.machon.io';
const email = 'facilitator@example.invalid';
const validCode = '01234567';
const auth = 'https://gjbsnxmbhxsvcblzgfts.supabase.co';
const foreign = 'https://kdg-foreign.invalid';
const org = '33333333-3333-4333-8333-333333333333';
const account = '44444444-4444-4444-8444-444444444444';
const key = 'sb_publishable_synthetic_production_xyz';
const jwtPart = value => Buffer.from(JSON.stringify(value)).toString('base64url');
const token = jwtPart({alg: 'HS256', typ: 'JWT'}) + '.' +
  jwtPart({sub: account, exp: Math.floor(Date.now() / 1000) + 3600, aud: 'authenticated'}) + '.c3ludGhldGlj';
const fixture = {schema_version: 1, environment_kind: 'production', app_origin: app,
  org_id: org, auth_url: auth, auth_public_key: key};
const web = fileURLToPath(new URL('../', import.meta.url));
const npm = process.env.npm_execpath;
assert.ok(npm, 'Start this proof with npm run test:production');
const proof = mkdtempSync(join(tmpdir(), 'kdg-production-frontend-'));
const checks = [];
const input = join(proof, 'public.json');
const out = join(proof, 'package');
const dist = join(out, 'dist');
const foreignEnv = 'https://fixture-auth.invalid';
const secretEnv = 'sb_secret_synthetic_environment_canary';
const hygieneEnv = {VITE_SUPABASE_URL: foreignEnv, VITE_SUPABASE_ANON_KEY: secretEnv,
  KDG_API_SERVICE_KEY: secretEnv, RELEASE_SHA: 'synthetic-unassigned-release-sha'};
const env = {...process.env, ...hygieneEnv};
delete env.KDG_LOCAL_WEB_CONFIG;
delete env.KDG_PRODUCTION_WEB_CONFIG;

function build(label, target, variables) {
  const run = spawnSync(process.execPath, [npm, 'run', 'build:production', '--', target], {
    cwd: web, env: {...env, ...variables}, encoding: 'utf8', timeout: 30000,
  });
  writeFileSync(join(proof, label + '.log'), run.stdout + run.stderr);
  assert.ifError(run.error);
  return run;
}

const text = (...path) => readFileSync(join(...path), 'utf8');
const sha256 = bytes => createHash('sha256').update(bytes).digest('hex');
const types = {'.html': 'text/html', '.js': 'application/javascript', '.css': 'text/css',
  '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml'};
let browser, passed = false;
try {
  writeFileSync(input, JSON.stringify(fixture), {flag: 'wx'});
  const selected = {KDG_PRODUCTION_WEB_CONFIG: input};
  for (const [name, variables] of [
    ['missing', {}],
    ['relative', {KDG_PRODUCTION_WEB_CONFIG: 'public.json'}],
    ['combined', {...selected, KDG_LOCAL_WEB_CONFIG: input}],
    ['local-only', {KDG_LOCAL_WEB_CONFIG: input}],
  ]) {
    const target = name === 'missing' ? out : join(proof, name);
    const refused = build(name, target, variables);
    assert.notEqual(refused.status, 0, name);
    assert.match(refused.stderr, /kdg_shell_configuration_invalid/);
    assert.ok(!existsSync(target));
  }
  const inApp = mkdtempSync(join(web, '.kdg-input-proof-'));
  try {
    const restricted = join(inApp, 'public.json');
    const linked = join(proof, 'indirect.json');
    const oversized = join(proof, 'oversized.json');
    writeFileSync(restricted, JSON.stringify(fixture));
    symlinkSync(restricted, linked, 'file');
    writeFileSync(oversized, ' '.repeat(8193));
    for (const [name, file] of [['in-app', restricted], ['linked-in-app', linked],
      ['directory-input', proof], ['oversized-input', oversized]]) {
      const refused = build(name, join(proof, name), {KDG_PRODUCTION_WEB_CONFIG: file});
      assert.notEqual(refused.status, 0, name);
      assert.match(refused.stderr, /kdg_shell_configuration_invalid/);
    }
  } finally {
    rmSync(inApp, {recursive: true, force: true});
  }
  for (const [name, changes] of [
    ['unknown-field', {api_origin: 'http://127.0.0.1:5177'}],
    ['private-key', {auth_public_key: secretEnv}],
    ['wrong-origin', {app_origin: foreign}],
    ['wrong-auth-origin', {auth_url: foreignEnv}],
    ['wrong-profile', {environment_kind: 'device_disposable'}],
  ]) {
    const config = join(proof, name + '.json');
    writeFileSync(config, JSON.stringify({...fixture, ...changes}), {flag: 'wx'});
    const refused = build(name, join(proof, name), {KDG_PRODUCTION_WEB_CONFIG: config});
    assert.notEqual(refused.status, 0, name);
    assert.match(refused.stderr, /kdg_shell_configuration_invalid/);
    assert.ok(!refused.stderr.includes(secretEnv));
  }
  const wrongMode = spawnSync(process.execPath, ['--input-type=module', '-e',
    "import {build} from 'vite'; await build({configFile:'shell-build.config.ts',build:{write:false}});"], {
    cwd: web, env: {...env, ...selected}, encoding: 'utf8', timeout: 30000,
  });
  assert.ifError(wrongMode.error);
  assert.notEqual(wrongMode.status, 0);
  assert.match(wrongMode.stderr, /kdg_shell_configuration_invalid/);
  checks.push('production_mode_and_closed_build_inputs');

  const occupied = join(proof, 'occupied');
  mkdirSync(occupied);
  mkdirSync(join(occupied, 'dist'));
  writeFileSync(join(occupied, 'dist', 'index.html'), 'existing');
  assert.notEqual(build('occupied', occupied, selected).status, 0);
  const jump = join(proof, 'jump');
  mkdirSync(join(proof, 'peer', 'target'), {recursive: true});
  symlinkSync(join(proof, 'peer', 'target'), jump, 'dir');
  assert.notEqual(build('noncanonical-output', jump + '/../occupied', selected).status, 0);
  assert.equal(text(occupied, 'dist', 'index.html'), 'existing');
  assert.deepEqual(readdirSync(occupied), ['dist']);
  assert.ok(!existsSync(join(proof, 'peer', 'occupied')));
  const built = build('actual-vite-build', out, selected);
  assert.equal(built.status, 0, built.stderr);
  checks.push('normal_workspace_vite_build_respects_existing_output');

  const receipt = JSON.parse(text(out, 'artifact.json'));
  const html = text(dist, 'index.html');
  const embedded = [...html.matchAll(/<script id="kdg-local-config" type="application\/json">([\s\S]*?)<\/script>/g)];
  assert.equal(embedded.length, 1);
  assert.deepEqual(JSON.parse(embedded[0][1]), fixture);
  assert.deepEqual(receipt.public_config, {app_origin: app, auth_url: auth, org_id: org,
    sha256: sha256(embedded[0][1])});
  assert.deepEqual(Object.keys(receipt).sort(), ['artifacts', 'environment_kind', 'public_config', 'schema_version']);
  const files = readdirSync(dist, {withFileTypes: true, recursive: true})
    .filter(entry => entry.isFile()).map(entry => join(entry.parentPath, entry.name).slice(dist.length + 1)).sort();
  assert.deepEqual(receipt.artifacts.map(({path}) => path).sort(), files);
  const assets = new Map();
  for (const artifact of receipt.artifacts) {
    const bytes = readFileSync(join(dist, artifact.path));
    const contents = bytes.toString('utf8');
    assert.equal(artifact.bytes, bytes.length);
    assert.equal(artifact.sha256, sha256(bytes));
    assert.doesNotMatch(contents, /https?:\/\/(?:localhost|127\.0\.0\.1|192\.168\.)|sb_secret_[A-Za-z0-9_-]+/);
    assert.ok(!contents.includes(foreignEnv) && !contents.includes(hygieneEnv.RELEASE_SHA));
    assets.set('/' + artifact.path, bytes);
  }
  assert.ok(!text(out, 'artifact.json').includes(key));
  const rejectDist = join(proof, 'artifact-guard');
  const rejectAssets = join(rejectDist, 'assets');
  mkdirSync(rejectAssets, {recursive: true});
  const sample = join(rejectAssets, 'sample.js');
  for (const entry of ['index.html', 'sw.js', 'manifest.webmanifest', 'icon.svg']) {
    writeFileSync(join(rejectDist, entry), '');
  }
  const canaries = [secretEnv, jwtPart({alg: 'HS256'}) + '.' + jwtPart({role: 'service_role'}) + '.synthetic',
    'http://[::1]:5177', 'https://[0:0:0:0:0:0:0:1]:8443', 'http://localhost:5177',
    'http://%6cocalhost:5177', 'https://10.22.33.44:8443', 'https://172.16.12.82:8443',
    'https://192.168.12.82:8443'];
  for (const value of canaries) {
    writeFileSync(sample, JSON.stringify(value));
    await assert.rejects(inventory(rejectDist), {message: 'kdg_public_artifact_invalid'});
  }
  writeFileSync(sample, 'void 0;');
  assert.equal((await inventory(rejectDist)).artifacts.length, 5);
  truncateSync(sample, 8 * 1024 * 1024 + 1);
  await assert.rejects(inventory(rejectDist), {message: 'kdg_public_artifact_invalid'});
  writeFileSync(sample, 'void 0;');
  writeFileSync(join(rejectAssets, 'sample.js.map'), '{}');
  await assert.rejects(inventory(rejectDist), {message: 'kdg_public_artifact_invalid'});
  rmSync(join(rejectAssets, 'sample.js.map'));
  symlinkSync(sample, join(rejectAssets, 'linked.js'), 'file');
  await assert.rejects(inventory(rejectDist), {message: 'kdg_public_artifact_invalid'});
  checks.push('artifact_inventory_public_identity_and_environment_isolation');

  const pwa = JSON.parse(text(dist, 'manifest.webmanifest'));
  assert.equal(pwa.start_url, '/');
  assert.equal(pwa.scope, '/');
  assert.equal(pwa.display, 'standalone');
  assert.equal(pwa.icons[0].src, '/icon.svg');
  assert.ok(assets.has('/icon.svg'));
  const worker = text(dist, 'sw.js');
  const shell = JSON.parse(worker.match(/,ASSETS=(\[[^\n]+\]);/)[1]);
  const expected = [...assets.keys()].filter(path => path !== '/sw.js')
    .map(path => path === '/index.html' ? '/' : path).sort();
  assert.deepEqual([...shell].sort(), expected);
  const precache = createHash('sha256');
  for (const path of shell) {
    precache.update(path).update('\0').update(assets.get(path === '/' ? '/index.html' : path)).update('\0');
  }
  assert.equal(worker.match(/const REVISION="([a-f0-9]{24})"/)[1], precache.digest('hex').slice(0, 24));
  checks.push('emitted_public_only_pwa_shell');

  browser = await chromium.launch({
    headless: true,
    executablePath: process.env.KDG_CHROMIUM_EXECUTABLE || undefined,
    args: ['--host-resolver-rules=MAP * ~NOTFOUND', '--no-proxy-server'],
  });
  async function open(origin, start = '/') {
    // Intercept every request. The exact HTTPS browser origins require no external DNS or credentials.
    const context = await browser.newContext({serviceWorkers: 'block'});
    const calls = [];
    await context.route('**/*', async route => {
      const request = route.request();
      const url = new URL(request.url());
      const headers = request.headers();
      calls.push({origin: url.origin, path: url.pathname, method: request.method(), search: url.search});
      const cors = {'access-control-allow-origin': app,
        'access-control-allow-headers': 'authorization,apikey,content-type,x-client-info,x-supabase-api-version',
        'access-control-allow-methods': 'POST, OPTIONS'};
      if (origin === app && url.origin === auth) {
        if (request.method() === 'OPTIONS') return route.fulfill({status: 204, headers: cors});
        if (headers.apikey !== key || request.method() !== 'POST') return route.abort();
        if (url.pathname === '/auth/v1/otp') {
          const body = request.postDataJSON();
          assert.equal(body.email, email);
          assert.equal(body.create_user, false);
          return route.fulfill({status: 200, headers: cors, json: {}});
        }
        if (url.pathname === '/auth/v1/verify') {
          const body = request.postDataJSON();
          assert.equal(body.email, email);
          assert.equal(body.token, validCode);
          assert.equal(body.type, 'email');
          return route.fulfill({status: 200, headers: cors, json: {access_token: token,
            refresh_token: 'synthetic-unused-refresh', expires_in: 3600, token_type: 'bearer', user: {
              id: account, aud: 'authenticated', app_metadata: {}, user_metadata: {}, created_at: '2026-11-25T10:00:00Z',
            }}});
        }
      }
      if (url.origin !== origin) return route.abort();
      if (origin === app && url.pathname.startsWith('/api/v1/') && request.method() === 'GET') {
        assert.equal(headers['x-service-key'], undefined);
        assert.equal(request.postData(), null);
        const headersOnly = {'cache-control': 'private, no-store'};
        if (url.pathname === '/api/v1/context' && !url.search && start === '/') {
          if (!headers.authorization) return route.fulfill({status: 401, headers: headersOnly,
            json: {error_id: 'authentication_required'}});
          assert.equal(headers.authorization, 'Bearer ' + token);
          return route.fulfill({status: 200, headers: headersOnly, json: {
            account_id: account, actor_id: '55555555-5555-4555-8555-555555555555',
            membership_id: '7', authorization_scope: {kind: 'organization', org_id: org},
            resource_scope: {kind: 'own_account', account_id: account},
            permission: 'kdg_capture.capture.read.own',
            decision_id: '66666666-6666-4666-8666-666666666666', checked_at: '2026-11-25T10:00:00Z',
          }});
        }
        if (url.pathname === '/api/v1/provision' && !url.search && start === '/') {
          assert.equal(headers.authorization, 'Bearer ' + token);
          return route.fulfill({status: 403, headers: headersOnly, json: {error_id: 'access_denied'}});
        }
        if (url.pathname === '/api/v1/admin/captures' && start === '/admin') {
          assert.equal(headers.authorization, 'Bearer ' + token);
          return route.fulfill({status: 200, headers: headersOnly, json: {account_id: account, org_id: org,
            from_date: url.searchParams.get('from_date'), to_date: url.searchParams.get('to_date'),
            limit: Number(url.searchParams.get('limit')), items: [], next_cursor: null}});
        }
        return route.abort();
      }
      const routeShell = url.pathname === '/' || (origin === app && url.pathname === '/admin');
      const path = routeShell ? '/index.html' : url.pathname;
      if (!assets.has(path)) return route.abort();
      return route.fulfill({status: 200, contentType: types[extname(path)], body: assets.get(path)});
    });
    const page = await context.newPage();
    page.setDefaultTimeout(10000);
    await page.goto(origin + start);
    return {page, calls};
  }

  async function signIn({page, calls}) {
    await page.getByRole('button', {name: 'Sign in', exact: true}).click();
    const emailInput = page.getByLabel('Email address', {exact: true});
    await emailInput.fill(email);
    await emailInput.press('Enter');
    const code = page.getByLabel('One-time code', {exact: true});
    await code.waitFor();
    const otpCalls = calls.filter(call => call.origin === auth && call.path === '/auth/v1/otp' && call.method === 'POST');
    assert.deepEqual(otpCalls.map(call => [...new URLSearchParams(call.search)]), [[['redirect_to', app + '/']]]);
    assert.equal(await code.getAttribute('minlength'), '8');
    for (const invalid of ['123456', '1234567a', '１２３４５６７８']) {
      await code.fill(invalid);
      assert.equal(await code.evaluate(input => input.validity.patternMismatch), true);
      await code.press('Enter');
      assert.equal(await code.inputValue(), invalid);
    }
    const overlength = validCode + '9';
    await page.context().grantPermissions(['clipboard-read', 'clipboard-write'], {origin: app});
    await page.evaluate(value => navigator.clipboard.writeText(value), overlength);
    await code.fill('');
    await code.press('Control+V');
    assert.equal(await code.inputValue(), overlength);
    assert.equal(await code.getAttribute('maxlength'), '9');
    assert.equal(await code.evaluate(input => input.validity.patternMismatch), true);
    await code.press('Enter');
    assert.equal(await code.inputValue(), overlength);
    assert.ok(!calls.some(call => call.origin === auth && call.path === '/auth/v1/verify'));
    await code.fill(validCode);
    assert.equal(await code.inputValue(), validCode);
    await code.press('Enter');
  }

  const trusted = await open(app);
  const page = trusted.page;
  await page.getByRole('heading', {name: 'Meld aan om voort te gaan', exact: true}).waitFor();
  assert.equal(await page.evaluate(() => isSecureContext), true);
  assert.equal(await page.evaluate(async () => (await fetch('/api/v1/context')).status), 401);
  const [checked, setup] = await Promise.all([
    page.waitForResponse(app + '/api/v1/context'), page.waitForResponse(app + '/api/v1/provision'), signIn(trusted),
  ]);
  assert.equal(checked.status(), 200);
  assert.equal(setup.status(), 403);
  assert.deepEqual(trusted.calls.filter(call => call.origin === auth && call.method === 'POST')
    .map(call => call.path), ['/auth/v1/otp', '/auth/v1/verify']);
  assert.ok(trusted.calls.every(call => [app, auth].includes(call.origin)));
  checks.push('trusted_https_auth_anonymous_denial_and_selected_org_setup');

  const admin = await open(app, '/admin');
  await admin.page.getByRole('heading', {name: 'Sign in to review', exact: true}).waitFor();
  await signIn(admin);
  await admin.page.getByRole('heading', {name: 'Observation history', exact: true}).waitFor();
  assert.deepEqual(admin.calls.filter(call => call.origin === auth && call.method === 'POST')
    .map(call => call.path), ['/auth/v1/otp', '/auth/v1/verify']);
  assert.ok(admin.calls.some(call => call.origin === app && call.path === '/api/v1/admin/captures'));
  assert.ok(admin.calls.every(call => [app, auth].includes(call.origin) && !['/api/v1/context', '/api/v1/provision'].includes(call.path)));
  checks.push('direct_admin_startup_and_selected_org_history');

  const refused = await open(foreign);
  await refused.page.getByRole('heading', {name: 'Could not open KDG Capture', exact: true}).waitFor();
  assert.equal(await refused.page.getByRole('button', {name: 'Sign in', exact: true}).count(), 0);
  assert.equal(await refused.page.evaluate(() => localStorage.length), 0);
  assert.ok(refused.calls.every(call => call.origin === foreign &&
    !/^\/(?:api|auth)\/|(?:LocalEntryRoute|email-auth)-/.test(call.path)));
  checks.push('foreign_origin_closes_before_auth_or_api');
  passed = true;
} finally {
  await browser?.close();
  writeFileSync(join(proof, 'result.json'), JSON.stringify({passed, checks, output: out}, null, 2) + '\n');
  console.log(JSON.stringify({passed, checks, proof, output: out}));
}
