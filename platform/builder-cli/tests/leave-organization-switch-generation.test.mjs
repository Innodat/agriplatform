import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { after, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { recipeSchema } from '../src/recipe.ts';
import { recoverScaffold } from '../src/scaffold-install.ts';

const root = fileURLToPath(new URL('../../../', import.meta.url));
const parent = join(root, 'platform/deployment/.local/leave-organization-switch-generation');
const pattern = 'web.leave-organization-switch.v1';
const current = JSON.parse(readFileSync(join(root, 'apps/leave.scaffold.json'), 'utf8'));
current.patterns = current.patterns.filter(value => !['web.leave-draft-discard.v1','web.leave-draft-return.v1'].includes(value));
const previous = { ...current, patterns: current.patterns.filter(value => value !== pattern) };
const seeds = ['App.tsx', 'DraftContext.tsx', 'DraftEditor.tsx', 'draft-controller.ts', 'leave-controller.ts', 'leave-session.ts'];
const templateRoot = join(root, 'platform/builder-cli/templates/application/leave');
const adoption = ['--regenerate', '--adopt-leave-organization-switch'];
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

function passed({ result }) {
  assert.equal(result.status, 0, result.stdout + result.stderr);
}

test('the opt-in generated owner consumes the switched editor and retains the predecessor seeds and API', () => {
  const fresh = generate(current, 'fresh'), original = generate(previous, 'opening');
  passed(fresh);
  passed(original);
  for (const name of seeds) {
    const path = 'web/src/' + name;
    assert.deepEqual(readFileSync(join(fresh.output, path)), readFileSync(join(templateRoot, 'editor-opening/organization-switch', path)), path);
    const predecessor = name === 'App.tsx' || name === 'leave-controller.ts' ? 'drafts' : name === 'leave-session.ts' ? '' : 'editor-opening';
    assert.deepEqual(readFileSync(join(original.output, path)), readFileSync(join(templateRoot, predecessor, path)), path);
  }
  assert.deepEqual(readFileSync(join(fresh.output, 'api/main.py')), readFileSync(join(original.output, 'api/main.py')));
  assert.match(readFileSync(join(fresh.output, 'web/scripts/test-entry.mjs'), 'utf8'), /service rejection is retryable/);
  assert.doesNotMatch(readFileSync(join(original.output, 'web/scripts/test-entry.mjs'), 'utf8'), /service rejection is retryable/);
  const env = { ...process.env };
  delete env.NODE_TEST_CONTEXT;
  const result = spawnSync(process.execPath, ['--test', '--test-isolation=none', 'web/scripts/test-entry.mjs'], { cwd: fresh.output, encoding: 'utf8', env });
  passed({ result });
  assert.match(result.stdout, /selection service rejection is retryable/);
  const missingEditorOpening = { ...current, patterns: current.patterns.filter(value => value !== 'web.leave-editor-opening.v1') };
  const anotherOwner = { ...current, owner_id: 'reference', deployment_manifest: 'apps/reference/deployment/manifest.json' };
  assert.equal(recipeSchema.safeParse(missingEditorOpening).success, false);
  assert.equal(recipeSchema.safeParse(anotherOwner).success, false);
});

test('exact explicit organization-switch adoption preserves all owner seeds', () => {
  const existing = generate(previous, 'adopt');
  passed(existing);
  const denied = generate(current, 'adopt', ['--regenerate']);
  assert.notEqual(denied.result.status, 0);
  const changed = generate({ ...current, display_name: 'Different Leave' }, 'adopt', adoption);
  assert.notEqual(changed.result.status, 0);
  const owned = seeds.map(name => join(existing.output, 'web/src', name));
  for (const path of owned) writeFileSync(path, readFileSync(path, 'utf8') + '\n// Owner customization\n');
  const manifest = JSON.parse(readFileSync(join(existing.output, '.generated-files.json'), 'utf8'));
  const seedPaths = Object.keys(manifest.files).filter(path => manifest.files[path].classification === 'seed');
  const before = new Map(seedPaths.map(path => [path, readFileSync(join(existing.output, path))]));
  passed(generate(current, 'adopt', adoption));
  for (const [path, bytes] of before) assert.deepEqual(readFileSync(join(existing.output, path)), bytes, path);
  passed(generate(current, 'adopt', ['--check']));
});

test('interrupted organization-switch adoption restores the previous generation', () => {
  const existing = generate(previous, 'recover');
  passed(existing);
  const manifestPath = join(existing.output, '.generated-files.json');
  const manifest = JSON.parse(readFileSync(manifestPath, 'utf8'));
  const before = new Map([...Object.keys(manifest.files), '.generated-files.json'].map(path => [path, readFileSync(join(existing.output, path))]));
  const script = `
    import {createHash} from 'node:crypto';
    import {renderLeave} from ${JSON.stringify(new URL('../src/leave-renderer.ts', import.meta.url).href)};
    import {recipeSchema} from ${JSON.stringify(new URL('../src/recipe.ts', import.meta.url).href)};
    import {installScaffold} from ${JSON.stringify(new URL('../src/scaffold-install.ts', import.meta.url).href)};
    const recipe=recipeSchema.parse(${JSON.stringify(current)});
    const files=renderLeave(recipe,${JSON.stringify(root)});
    const hash=value=>createHash('sha256').update(JSON.stringify(value)).digest('hex');
    const identity={generator:'builder-v1',template:'leave-entry-v1',recipe:hash(recipe),source:hash(files)};
    installScaffold(${JSON.stringify(existing.output)},files,identity,{afterWrite(){process.kill(process.pid,'SIGKILL');}},undefined,false,false,false,false,false,false,true);
  `;
  const interrupted = spawnSync(process.execPath, ['--input-type=module', '-e', script], { encoding: 'utf8' });
  assert.equal(interrupted.signal, 'SIGKILL', interrupted.stdout + interrupted.stderr);
  recoverScaffold(existing.output);
  for (const [path, bytes] of before) assert.deepEqual(readFileSync(join(existing.output, path)), bytes, path);
  assert.equal(existsSync(join(existing.output, '.scaffold-install-state')), false);
  passed(generate(current, 'recover', adoption));
});
