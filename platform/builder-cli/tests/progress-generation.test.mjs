import assert from 'node:assert/strict';
import {spawnSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, symlinkSync, writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {dirname, join} from 'node:path';
import {test} from 'node:test';
import {fileURLToPath} from 'node:url';
import {recipeSchema} from '../src/recipe.ts';
import {renderLeave} from '../src/leave-renderer.ts';
import {renderShell} from '../src/shell-renderer.ts';
import {installScaffold} from '../src/scaffold-install.ts';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const generator = fileURLToPath(new URL('../src/generate.ts', import.meta.url));
const recipePath = fileURLToPath(new URL('../examples/application-shell.json', import.meta.url));
const npm = process.env.SCAFFOLD_NPM ?? join(dirname(process.execPath), 'npm');
const reporterPath = 'web/scripts/report-progress.mjs';

function identityFor(recipe, files, template) {
  const hash = (value) => createHash('sha256').update(JSON.stringify(value)).digest('hex');
  return {generator: 'builder-v1', template, recipe: hash(recipeSchema.parse(recipe)), source: hash(files)};
}

function previousScaffold(output, recipe, renderer, template) {
  const files = renderer(recipe, root);
  delete files[reporterPath];
  installScaffold(output, files, identityFor(recipe, files, template));
}

function run(executable, args, cwd, extraEnvironment = {}) {
  const env = {...process.env, PATH: dirname(process.execPath) + ':' + process.env.PATH, ...extraEnvironment};
  delete env.NODE_TEST_CONTEXT;
  return spawnSync(executable, args, {cwd, env, encoding: 'utf8', timeout: 20000});
}

function passed(result) {
  assert.equal(result.status, 0, [result.stdout, result.stderr, result.error].filter(Boolean).join('\n'));
}

test('first-story client and build reporting upgrades an existing generated shell and preserves owner evidence', {timeout: 40000}, (t) => {
  const custody = join(root, 'platform/deployment/.local');
  mkdirSync(custody, {recursive: true});
  const fixture = mkdtempSync(join(custody, 'studio-progress-'));
  t.after(() => rmSync(fixture, {recursive: true, force: true}));
  const config = join(fixture, 'recipe.json');
  const recipe = JSON.parse(readFileSync(recipePath, 'utf8'));
  const application = 'progress_shell';
  recipe.owner_id = application;
  recipe.deployment_manifest = `apps/${application}/deployment/manifest.json`;
  writeFileSync(config, JSON.stringify(recipe));
  const output = join(fixture, 'apps', application);
  const generate = (mode = []) => run(process.execPath, [generator, '--config', config, '--output', output, ...mode], root);

  const reporter = join(fixture, 'platform/builder-studio');
  mkdirSync(reporter, {recursive: true});
  for (const filename of ['progress_records.py', 'report_progress.py', 'sprint_tracker.py']) {
    copyFileSync(join(root, 'platform/builder-studio', filename), join(reporter, filename));
  }
  const artifacts = join(fixture, '_bmad-output/implementation-artifacts');
  mkdirSync(artifacts, {recursive: true});
  const spec = join(artifacts, 'spec-1-1-first-check.md');
  const story = '1-1-first-check';
  writeFileSync(spec, `---\nstatus: in-progress\napplication: ${application}\nstory_key: ${story}\n---\n`);
  const hook = (transition) => run('python3', ['-B', join(reporter, 'sprint_tracker.py'), '--spec', spec, transition], fixture);
  passed(hook('start'));
  const tracker = join(artifacts, `${application}-sprint-status.yaml`);
  assert.match(readFileSync(tracker, 'utf8'), /1-1-first-check: in-progress/);
  assert.equal(existsSync(output), false);
  previousScaffold(output, recipe, renderShell, 'shell-v1');
  const generatedReporter = join(output, reporterPath);
  const manifest = join(output, '.generated-files.json');
  const priorManifest = readFileSync(manifest, 'utf8');
  passed(generate(['--check']));
  assert.equal(readFileSync(manifest, 'utf8'), priorManifest);
  assert.equal(existsSync(generatedReporter), false);
  const current = renderShell(recipe, root);
  assert.throws(
    () => installScaffold(output, current, identityFor(recipe, current, 'shell-v1'), {
      afterWrite() {
        if (existsSync(generatedReporter)) throw new Error('Interrupted while adding the reporter');
      },
    }),
    /scaffold_install_failed/,
  );
  assert.equal(readFileSync(manifest, 'utf8'), priorManifest);
  assert.equal(existsSync(generatedReporter), false);
  writeFileSync(generatedReporter, 'Existing owner file');
  assert.match(generate(['--regenerate']).stdout, /scaffold_conflict/);
  assert.equal(readFileSync(generatedReporter, 'utf8'), 'Existing owner file');
  rmSync(generatedReporter);
  passed(generate(['--regenerate']));
  assert.equal(JSON.parse(readFileSync(manifest, 'utf8')).files[reporterPath].classification, 'generated');

  const web = join(output, 'web');
  // Resolve the same locked versions as the maintained scaffold consumer. A
  // disposable app under platform/deployment can otherwise pick up root Vite 7.
  const consumer = createRequire(join(root, 'apps/leave/web/package.json'));
  const dependencies = join(web, 'node_modules');
  mkdirSync(join(dependencies, '.bin'), {recursive: true});
  mkdirSync(join(dependencies, '@vitejs'), {recursive: true});
  const expected = JSON.parse(readFileSync(join(web, 'package.json'), 'utf8')).devDependencies;
  for (const name of ['vite', '@vitejs/plugin-react']) {
    const base = consumer.resolve.paths(name).map(path => join(path, name))
      .find(path => existsSync(join(path, 'package.json')));
    assert.ok(base, `missing ${name} in the selected build fixture dependencies`);
    assert.equal(JSON.parse(readFileSync(join(base, 'package.json'), 'utf8')).version, expected[name]);
    symlinkSync(base, join(dependencies, name), 'dir');
  }
  symlinkSync('../vite/bin/vite.js', join(dependencies, '.bin/vite'));
  const ownerSeed = join(web, 'src/api/health.ts');
  const before = readFileSync(ownerSeed, 'utf8');
  const command = (name) => run(process.execPath, [npm, '--prefix', web, 'run', name], fixture, {
    STUDIO_PROGRESS_STORY: story,
    npm_config_cache: join(fixture, 'npm-cache'),
    npm_config_update_notifier: 'false',
    NODE_OPTIONS: '--test-isolation=none --test-name-pattern="^own API health"',
  });
  writeFileSync(ownerSeed, 'throw new Error("private witness output");\n' + before);
  const failed = command('test:client');
  assert.equal(failed.status, 1, failed.stderr);
  assert.match(failed.stdout + failed.stderr, /private witness output/, String(failed.error ?? ''));
  writeFileSync(ownerSeed, before + '\n// Kept owner edit.\n');
  passed(command('test:client'));
  passed(command('build'));
  assert.ok(existsSync(join(web, 'dist/index.html')));
  const terminated = run(process.execPath, [
    generatedReporter, 'testing', 'signal-probe', '--', 'python3', '-c',
    'import os, signal; signal.signal(signal.SIGPIPE, signal.SIG_DFL); os.kill(os.getpid(), signal.SIGPIPE)',
  ], fixture, {STUDIO_PROGRESS_STORY: story});
  assert.equal(terminated.status, 141, terminated.stderr);
  passed(hook('review'));
  assert.match(readFileSync(tracker, 'utf8'), /1-1-first-check: review/);

  const milestone = join(output, 'studio-milestones/epic-1.json');
  const recorded = readFileSync(milestone, 'utf8');
  const entries = Object.values(JSON.parse(recorded).activity);
  assert.deepEqual(entries.map(({application, story, stage, check, result}) =>
    ({application, story, stage, check, result})), [
    {application, story, stage: 'testing', check: 'client', result: 'failed'},
    {application, story, stage: 'testing', check: 'client', result: 'passed'},
    {application, story, stage: 'development', check: 'build', result: 'passed'},
    {application, story, stage: 'testing', check: 'signal-probe', result: 'cancelled'},
  ]);
  assert.ok(entries.every(entry => entry.finished_at > entry.started_at && entry.elapsed_seconds > 0));
  assert.doesNotMatch(recorded, /private witness output/);
  for (const mode of ['--regenerate', '--check']) passed(generate([mode]));
  assert.equal(readFileSync(milestone, 'utf8'), recorded);
  assert.match(readFileSync(ownerSeed, 'utf8'), /Kept owner edit/);
  const view = run('python3', ['-B', '-c',
    'import sys; from pathlib import Path; sys.path.insert(0, sys.argv[1]); import studio; ' +
    'print(studio.render(Path(sys.argv[2]), portfolio_only=True))',
    join(root, 'platform/builder-studio'), fixture], fixture);
  passed(view);
  assert.match(view.stdout, /id="app-progress_shell-story-1-1-first-check"/);
  assert.match(view.stdout, /Client · 2 attempts · 1 retry/);
  assert.match(view.stdout, /Attempt 1 · Failed/);
  assert.match(view.stdout, /Attempt 2 · Passed/);
  assert.match(view.stdout, /Build · 1 attempt · 0 retries/);
  assert.match(view.stdout, /Attempt 1 · Cancelled/);
  assert.doesNotMatch(view.stdout, /private witness output/);
});

test('an authorized Leave profile upgrade also adopts reporting from the prior scaffold', (t) => {
  const custody = join(root, 'platform/deployment/.local');
  mkdirSync(custody, {recursive: true});
  const fixture = mkdtempSync(join(custody, 'studio-progress-leave-'));
  t.after(() => rmSync(fixture, {recursive: true, force: true}));
  const output = join(fixture, 'apps', 'leave');
  const examples = new URL('../examples/', import.meta.url);
  const prior = JSON.parse(readFileSync(new URL('leave-entry.json', examples), 'utf8'));
  const next = fileURLToPath(new URL('leave-context.json', examples));
  previousScaffold(output, prior, renderLeave, 'leave-entry-v1');
  const manifest = join(output, '.generated-files.json');
  const oldManifest = readFileSync(manifest, 'utf8');
  const generate = (...flags) =>
    run(process.execPath, [generator, '--config', next, '--output', output, ...flags], root);
  assert.match(generate('--regenerate').stdout, /scaffold_identity_invalid/);
  assert.equal(readFileSync(manifest, 'utf8'), oldManifest);
  passed(generate('--regenerate', '--adopt-leave-context'));
  assert.ok(existsSync(join(output, 'api/draft_context.py')));
  assert.ok(existsSync(join(output, reporterPath)));
  passed(generate('--check'));
});
