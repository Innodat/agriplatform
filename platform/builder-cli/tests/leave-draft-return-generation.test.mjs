import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { after, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { recipeSchema } from '../src/recipe.ts';
import { recoverScaffold } from '../src/scaffold-install.ts';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const parent = join(root, 'platform/deployment/.local/leave-draft-return-generation');
const pattern = 'web.leave-draft-return.v1';
const predecessor = 'web.leave-draft-discard.v1';
const current = JSON.parse(readFileSync(join(root, 'apps/leave.scaffold.json'), 'utf8'));
const previous = { ...current, patterns: current.patterns.filter(value => value !== pattern) };
const ownerSeeds = ['App.tsx', 'DraftChoices.tsx', 'DraftContext.tsx', 'DraftEditor.tsx',
  'draft-controller.ts', 'draft-editor-controller.ts', 'leave-controller.ts', 'leave-session.ts'];
const adoption = ['--regenerate', '--adopt-leave-draft-return'];
mkdirSync(parent, { recursive: true });
const fixture = mkdtempSync(join(parent, 'proof-'));
after(() => rmSync(fixture, { recursive: true, force: true }));

function generate(recipe, name, flags = []) {
  const config = join(fixture, name + '.json');
  const output = join(fixture, name, 'apps/leave');
  writeFileSync(config, JSON.stringify(recipe));
  const result = spawnSync(process.execPath, [join(root, 'platform/builder-cli/src/generate.ts'), '--config', config, '--output', output, ...flags], { encoding: 'utf8' });
  return { output, result };
}

function passed({ output, result }) {
  assert.equal(result.status, 0, result.stdout + result.stderr);
  return output;
}

const contents = (output, path) => readFileSync(join(output, path), 'utf8');
const manifest = output => JSON.parse(contents(output, '.generated-files.json'));

test('fresh draft return matches the maintained owner seeds and preserves the earlier profile', () => {
  const recovery = passed(generate(current, 'recovery'));
  const old = passed(generate(previous, 'previous'));
  const files = manifest(recovery).files;
  assert.deepEqual(Object.keys(files), Object.keys(manifest(old).files));
  for (const name of ownerSeeds) {
    const path = 'web/src/' + name;
    assert.equal(contents(recovery, path), contents(join(root, 'apps/leave'), path), path);
    assert.equal(files[path].classification, 'seed');
  }
  for (const path of Object.keys(files).filter(path => path.startsWith('api/') || path.startsWith('deployment/'))) {
    assert.equal(contents(recovery, path), contents(old, path), path);
  }
  assert.match(contents(recovery, 'web/src/leave-session.ts'), /recoverDraft/);
  assert.doesNotMatch(contents(old, 'web/src/leave-session.ts'), /recoverDraft/);
  assert.match(contents(recovery, 'web/src/DraftEditor.tsx'), /Only your saved changes were restored/);
  assert.doesNotMatch(contents(old, 'web/src/DraftEditor.tsx'), /Only your saved changes were restored/);
  for (const path of ['AGENTS.md', 'web/README.md', 'SCAFFOLD.md']) {
    const previousGuide=contents(old,path),currentGuide=contents(recovery,path);
    assert.ok(currentGuide.startsWith(previousGuide),path);
    assert.match(previousGuide,/--adopt-leave-draft-discard/);
    assert.match(currentGuide,/--adopt-leave-draft-return/);
    assert.doesNotMatch(previousGuide,/--adopt-leave-draft-return/);
  }
  assert.equal(recipeSchema.safeParse({ ...current, patterns: current.patterns.filter(value => value !== predecessor) }).success, false);
  assert.equal(recipeSchema.safeParse({ ...current, owner_id: 'reference', deployment_manifest: 'apps/reference/deployment/manifest.json' }).success, false);
});

test('only exact explicit draft-return adoption keeps all existing owner seeds', () => {
  const output = passed(generate(previous, 'adopt'));
  writeFileSync(join(output, 'web/src/leave-session.ts'), contents(output, 'web/src/leave-session.ts') + '\n// Existing owner customization\n');
  const seeds = new Map(Object.entries(manifest(output).files).filter(([, data]) => data.classification === 'seed')
    .map(([path]) => [path, contents(output, path)]));
  for (const flags of [['--regenerate'], ['--regenerate', '--adopt-leave-draft-discard'], adoption.slice(1), [...adoption, '--adopt-leave-draft-discard']]) {
    assert.notEqual(generate(current, 'adopt', flags).result.status, 0);
  }
  assert.notEqual(generate({ ...current, display_name: 'Different Leave' }, 'adopt', adoption).result.status, 0);
  passed(generate(current, 'adopt', adoption));
  for (const [path, bytes] of seeds) assert.equal(contents(output, path), bytes, path);
  assert.match(contents(output, 'AGENTS.md'), /--adopt-leave-draft-return/);
  passed(generate(current, 'adopt', ['--check']));
});

test('interrupted draft-return adoption restores the earlier file bytes and permits an exact retry', () => {
  const output = passed(generate(previous, 'recover'));
  const before = new Map([...Object.keys(manifest(output).files), '.generated-files.json'].map(path => [path, contents(output, path)]));
  const script = `
    import { createHash } from 'node:crypto';
    import { renderLeave } from ${JSON.stringify(new URL('../src/leave-renderer.ts', import.meta.url).href)};
    import { recipeSchema } from ${JSON.stringify(new URL('../src/recipe.ts', import.meta.url).href)};
    import { installScaffold } from ${JSON.stringify(new URL('../src/scaffold-install.ts', import.meta.url).href)};
    const recipe = recipeSchema.parse(${JSON.stringify(current)});
    const files = renderLeave(recipe, ${JSON.stringify(root)});
    const hash = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');
    const identity = { generator: 'builder-v1', template: 'leave-entry-v1', recipe: hash(recipe), source: hash(files) };
    installScaffold(${JSON.stringify(output)}, files, identity, { afterWrite() {
      process.kill(process.pid, 'SIGKILL');
    } }, undefined, false, false, false, false, false, false, false, false, true);
  `;
  const interrupted = spawnSync(process.execPath, ['--input-type=module', '-e', script], { encoding: 'utf8' });
  assert.equal(interrupted.signal, 'SIGKILL', interrupted.stdout + interrupted.stderr);
  assert.ok(existsSync(join(output, '.scaffold-install-state')));
  recoverScaffold(output);
  for (const [path, bytes] of before) assert.equal(contents(output, path), bytes, path);
  assert.equal(existsSync(join(output, '.scaffold-install-state')), false);
  passed(generate(current, 'recover', adoption));
});
