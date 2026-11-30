import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { after, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { recipeSchema } from '../src/recipe.ts';
import { recoverScaffold } from '../src/scaffold-install.ts';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const parent = join(root, 'platform/deployment/.local/leave-draft-discard-generation');
const pattern = 'web.leave-draft-discard.v1';
const current = JSON.parse(readFileSync(join(root, 'apps/leave.scaffold.json'), 'utf8'));
current.patterns = current.patterns.filter(value => value !== 'web.leave-draft-return.v1');
const previous = { ...current, patterns: current.patterns.filter(value => value !== pattern) };
const addedTest = 'api/tests/test_draft_discard.py';
const ownerSeeds = [
  'api/main.py', 'api/drafts.py', 'api/tests/test_drafts.py', addedTest, 'web/src/api/leave.ts',
  'web/src/draft-editor-controller.ts', 'web/src/DraftContext.tsx', 'web/src/DraftEditor.tsx',
];
const discardOverlay = 'platform/builder-cli/templates/application/leave/editor-opening/organization-switch/draft-discard';
const recoveryOverlays = new Set(['web/src/draft-editor-controller.ts','web/src/DraftContext.tsx','web/src/DraftEditor.tsx']);
const adoption = ['--regenerate', '--adopt-leave-draft-discard'];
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

test('fresh D4 matches the maintained Leave seeds and the earlier profile excludes discard', () => {
  const discard = passed(generate(current, 'discard'));
  const old = passed(generate(previous, 'predecessor'));
  for (const path of ownerSeeds) {
    assert.equal(contents(discard, path), contents(join(root, recoveryOverlays.has(path) ? discardOverlay : 'apps/leave'), path), path);
    assert.equal(manifest(discard).files[path].classification, 'seed');
  }
  for (const path of ['api/migrations/versions/0005_drafts.py', 'api/migrations/versions/0006_draft_input_version.py']) {
    assert.equal(contents(discard, path), contents(old, path));
  }
  for (const path of ['AGENTS.md', 'api/AGENTS.md', 'api/README.md', 'web/README.md']) {
    assert.match(contents(discard, path), /--adopt-leave-draft-discard/);
    assert.doesNotMatch(contents(old, path), /--adopt-leave-draft-discard/);
  }
  assert.match(contents(discard, 'api/main.py'), /drafts\/\{draft_id\}\/discard/);
  assert.match(contents(discard, 'web/src/DraftEditor.tsx'), /Discard draft/);
  assert.doesNotMatch(contents(old, 'api/main.py'), /drafts\/\{draft_id\}\/discard/);
  assert.doesNotMatch(contents(old, 'web/src/DraftEditor.tsx'), /Discard draft/);
  assert.equal(existsSync(join(old, addedTest)), false);

  const missingPredecessor = { ...current, patterns: current.patterns.filter(value => value !== 'web.leave-organization-switch.v1') };
  const wrongOwner = { ...current, owner_id: 'reference', deployment_manifest: 'apps/reference/deployment/manifest.json' };
  assert.equal(recipeSchema.safeParse(missingPredecessor).success, false);
  assert.equal(recipeSchema.safeParse(wrongOwner).success, false);
});

test('exact explicit D4 adoption keeps every existing owner seed', () => {
  const output = passed(generate(previous, 'adopt'));
  const before = manifest(output);
  writeFileSync(join(output, 'api/main.py'), contents(output, 'api/main.py') + '\n# Owner customization\n');
  const seeds = new Map(Object.entries(before.files).filter(([, data]) => data.classification === 'seed')
    .map(([path]) => [path, contents(output, path)]));
  assert.notEqual(generate(current, 'adopt', ['--regenerate']).result.status, 0);
  assert.notEqual(generate({ ...current, display_name: 'Different Leave' }, 'adopt', adoption).result.status, 0);
  passed(generate(current, 'adopt', adoption));
  for (const [path, bytes] of seeds) assert.equal(contents(output, path), bytes, path);
  assert.equal(contents(output, addedTest), contents(join(root, 'apps/leave'), addedTest));
  passed(generate(current, 'adopt', ['--check']));
});

test('interrupted D4 adoption restores existing owner files and removes only the newly added test', () => {
  const output = passed(generate(previous, 'recover'));
  const previousManifest = manifest(output);
  const before = new Map([...Object.keys(previousManifest.files), '.generated-files.json'].map(path => [path, contents(output, path)]));
  const script = `
    import { createHash } from 'node:crypto';
    import { readFileSync } from 'node:fs';
    import { renderLeave } from ${JSON.stringify(new URL('../src/leave-renderer.ts', import.meta.url).href)};
    import { recipeSchema } from ${JSON.stringify(new URL('../src/recipe.ts', import.meta.url).href)};
    import { installScaffold } from ${JSON.stringify(new URL('../src/scaffold-install.ts', import.meta.url).href)};
    const output = ${JSON.stringify(output)};
    const recipe = recipeSchema.parse(${JSON.stringify(current)});
    const files = renderLeave(recipe, ${JSON.stringify(root)});
    const hash = value => createHash('sha256').update(JSON.stringify(value)).digest('hex');
    const identity = { generator:'builder-v1', template:'leave-entry-v1', recipe:hash(recipe), source:hash(files) };
    const earlier = JSON.parse(readFileSync(output + '/.generated-files.json')).files;
    const writes = Object.keys(files).filter(path => files[path].classification === 'generated' || !earlier[path]);
    const trigger = writes.indexOf(${JSON.stringify(addedTest)}) + 1;
    installScaffold(output, files, identity, { afterWrite(step) {
      if (step === trigger) process.kill(process.pid, 'SIGKILL');
    } }, undefined, false, false, false, false, false, false, false, true);
  `;
  const interrupted = spawnSync(process.execPath, ['--input-type=module', '-e', script], { encoding: 'utf8' });
  assert.equal(interrupted.signal, 'SIGKILL', interrupted.stdout + interrupted.stderr);
  assert.equal(existsSync(join(output, addedTest)), true);
  recoverScaffold(output);
  for (const [path, bytes] of before) assert.equal(contents(output, path), bytes, path);
  assert.equal(existsSync(join(output, addedTest)), false);
  passed(generate(current, 'recover', adoption));
});
