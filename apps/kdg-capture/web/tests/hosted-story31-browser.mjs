import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { once } from 'node:events';
import { readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, join } from 'node:path';
import { setTimeout as delay } from 'node:timers/promises';
import { createLocalShellServer } from '../scripts/serve-local-shell.mjs';

const root = process.cwd();
const path = process.argv[2];
const config = JSON.parse(readFileSync(path));
const directory = dirname(path);
const configFile = join(directory, 'browser-public-input.json');
writeFileSync(configFile, JSON.stringify(config.public));
const build = spawnSync(process.execPath, ['apps/kdg-capture/web/tests/own-shell-proof.mjs', '--build-only'], {
  cwd: root, env: { ...process.env, KDG_LOCAL_WEB_CONFIG: configFile }, encoding: 'utf8', timeout: 65000,
});
writeFileSync(join(directory, 'browser-build.log'), build.stdout + build.stderr);
assert.equal(build.status, 0, 'hosted_browser_build');
const artifact = JSON.parse(build.stdout.trim().split('\n').at(-1));
assert.equal(artifact.passed, true);
const assets = ['index.html', 'sw.js', 'manifest.webmanifest', 'icon.svg',
  ...readdirSync(join(artifact.dist, 'assets')).map(name => 'assets/' + name)];
const assetHashes = Object.fromEntries(assets.map(name =>
  [name, createHash('sha256').update(readFileSync(join(artifact.dist, name))).digest('hex')]));
const host = createLocalShellServer({ dist: artifact.dist, configFile });
host.listen(0, '127.0.0.1');
await once(host, 'listening');
const origin = 'http://127.0.0.1:' + host.address().port;
const require = createRequire(join(root, 'platform/deployment/.local/scaffold-application/proof-dI2Gy9/root/package.json'));
const { chromium, expect } = require('@playwright/test');
const executablePath = join(root, 'platform/deployment/.local/web-baseline-qualification/browsers/chromium_headless_shell-1248/chrome-headless-shell-linux64/chrome-headless-shell');
let browser;
let phase = 'startup';
const checks = [];
process.once('SIGTERM', () => {
  process.exitCode = 1;
  void browser?.close().catch(() => {});
});

async function mailbox() {
  const response = await fetch(config.mail + '/api/v1/messages', { signal: AbortSignal.timeout(2000) });
  assert.ok(response.ok);
  return (await response.json()).messages;
}

async function signIn(page, email) {
  const seen = new Set((await mailbox()).map(message => message.ID));
  await page.getByRole('button', { name: 'Sign in', exact: true }).click();
  await page.getByLabel('Email address', { exact: true }).fill(email);
  await page.getByLabel('Email address', { exact: true }).press('Enter');
  const codeBox = page.getByLabel('One-time code', { exact: true });
  await codeBox.waitFor();
  const expires = performance.now() + 10000;
  while (performance.now() < expires) {
    const message = (await mailbox()).find(item => !seen.has(item.ID) && item.To.some(recipient => recipient.Address === email));
    if (message) {
      const content = await fetch(config.mail + '/api/v1/message/' + message.ID, { signal: AbortSignal.timeout(2000) });
      const codes = new Set((await content.json()).HTML.match(/(?<!\d)\d{6}(?!\d)/g));
      assert.equal(codes.size, 1);
      await codeBox.fill(codes.values().next().value);
      await codeBox.press('Enter');
      return;
    }
    await delay(100);
  }
  throw Error('browser_code_not_delivered');
}

async function pageFor(path) {
  const context = await browser.newContext({ viewport: { width: 390, height: 844 } });
  await context.route('**/*', route => {
    const destination = new URL(route.request().url()).origin;
    return [origin, config.public.auth_url].includes(destination) ? route.continue() : route.abort();
  });
  const page = await context.newPage();
  page.setDefaultTimeout(12000);
  await page.goto(origin + path);
  return page;
}

try {
  browser = await chromium.launch({ executablePath, headless: true });
  phase = 'own_email_and_provision';
  const own = await pageFor('/');
  await signIn(own, config.capturer);
  await expect(own.getByRole('button', { name: 'Nuwe waarneming', exact: true })).toBeVisible();
  await expect(own.getByText('Vanlyn opstelling is voltooi.', { exact: false })).toBeVisible();
  await expect(own.getByRole('link', { name: 'Gaan na administrasie', exact: true })).toHaveCount(0);
  checks.push('mounted_sdk_email_code_own_admission_and_offline_setup');

  phase = 'admin_email_and_audit';
  const admin = await pageFor('/admin');
  await signIn(admin, config.reviewer);
  await expect(admin.getByRole('heading', { name: 'Observation history', exact: true })).toBeVisible();
  await admin.locator('#capture-' + config.capture).click();
  await expect(admin.getByRole('heading', { name: 'Observation details', exact: true })).toBeVisible();
  await admin.getByRole('button', { name: 'Show audit', exact: true }).click();
  await expect(admin.getByRole('heading', { name: 'Read-only audit', exact: true })).toBeVisible();
  await expect(admin.locator('#observation-audit').getByText('Synthetic Capturer', { exact: true }).first()).toBeVisible();
  checks.push('mounted_sdk_email_code_admin_detail_and_retained_actor_display');
} catch (error) {
  console.error(JSON.stringify({ phase, type: error.name }));
  process.exitCode = 1;
} finally {
  await browser?.close();
  host.closeAllConnections();
  await new Promise(resolve => host.close(resolve));
  writeFileSync(join(directory, 'browser-result.json'), JSON.stringify({ checks, artifact, assetHashes, phase }, null, 2) + '\n');
}
