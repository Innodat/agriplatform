const { test } = require('node:test');
const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { mkdtempSync, mkdirSync, writeFileSync, rmSync } = require('node:fs');
const { tmpdir } = require('node:os');
const { join } = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

test('selecting a rollout in an epic opens and focuses that rollout', async (t) => {
  const root = mkdtempSync(join(tmpdir(), 'studio-rollout-browser-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  mkdirSync(join(root, 'apps/field'), { recursive: true });
  const artifacts = join(root, '_bmad-output/implementation-artifacts');
  mkdirSync(artifacts, { recursive: true });
  writeFileSync(join(artifacts, 'field-sprint-status.yaml'),
    'development_status:\n  epic-1: in-progress\n  1-1-capture: review\n');
  for (const rollout of ['initial-pilot', 'second-pilot']) {
    execFileSync('python3', ['-B', join(__dirname, 'report_progress.py'), '--root', root,
      'gate', '--app', 'field', '--epic', '1', '--rollout', rollout, '--gate', 'publish', 'request']);
  }
  const html = execFileSync('python3', ['-B', '-c',
    'from pathlib import Path; import sys, studio; print(studio.render(Path(sys.argv[1]), output_dir=Path(sys.argv[1])))',
    root], { cwd: __dirname });
  const pageFile = join(root, 'studio.html');
  writeFileSync(pageFile, html);

  const browser = await chromium.launch();
  t.after(() => browser.close());
  for (const width of [1440, 390]) {
    const page = await browser.newPage({ viewport: { width, height: 850 } });
    await page.goto(pathToFileURL(pageFile).href);
    await page.locator('#app-field > summary').click();
    await page.locator('#app-field-epic-1 > summary').click();
    await page.getByRole('button', { name: /second-pilot/ }).focus();
    await page.keyboard.press('Enter');
    const timeline = page.locator('#app-field-tab-timeline');
    assert.equal(await timeline.getAttribute('aria-selected'), 'true');
    assert.equal(await page.locator('#app-field-rollout-second-pilot').getAttribute('open'), '');
    assert.equal(await page.locator('#app-field-rollout-initial-pilot').getAttribute('open'), null);
    assert.equal(await page.locator('#app-field-rollout-second-pilot > summary:focus').count(), 1);
    await page.close();
  }
});
