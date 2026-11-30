import {createHash} from 'node:crypto';
import {constants} from 'node:fs';
import {mkdir, open, opendir, readFile, rm, writeFile} from 'node:fs/promises';
import {isAbsolute, join, resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

const web = fileURLToPath(new URL('../', import.meta.url));
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const required = ['index.html', 'sw.js', 'manifest.webmanifest', 'icon.svg'];
// Match the existing public-shell host's artifact bounds.
const maxFileBytes = 8 * 1024 * 1024;
const maxTotalBytes = 32 * 1024 * 1024;

function unsafeContent(text) {
  if (/sb_secret_[A-Za-z0-9_-]+/.test(text)) return true;
  for (const [, payload] of text.matchAll(/(?<![A-Za-z0-9_-])eyJ[A-Za-z0-9_-]*\.([A-Za-z0-9_-]+)\.[A-Za-z0-9_-]+/g)) {
    try {
      if (JSON.parse(Buffer.from(payload, 'base64url').toString()).role === 'service_role') return true;
    } catch {}
  }
  for (const [origin] of text.matchAll(/https?:\/\/(?:[^\s\/@'"<>`\\]+@)?(?:\[[0-9a-f:.]+\]|[a-z0-9.%_-]+)/gi)) {
    let host;
    try {
      host = new URL(origin).hostname.replace(/\.$/, '');
    } catch {
      continue;
    }
    if (host === 'localhost' || host.endsWith('.localhost') || host === '[::1]' || host === '[::]') return true;
    const mapped = host.match(/^\[::ffff:([a-f0-9]{1,4}):[a-f0-9]{1,4}\]$/);
    if (!mapped && !/^\d+\.\d+\.\d+\.\d+$/.test(host)) continue;
    const [first, second] = mapped ? [parseInt(mapped[1], 16) >> 8, parseInt(mapped[1], 16) & 255] : host.split('.').map(Number);
    if (first === 0 || first === 10 || first === 127 || (first === 172 && second >= 16 && second <= 31) ||
        (first === 192 && second === 168)) return true;
  }
  return false;
}

export async function inventory(dist) {
  const artifacts = [];
  let bytesRead = 0;
  let html;
  const invalid = () => Error('kdg_public_artifact_invalid');
  async function inspect(path, entry) {
    if (!entry.isFile() || artifacts.length >= 256) throw invalid();
    const file = await open(join(dist, path), constants.O_RDONLY | constants.O_NONBLOCK | constants.O_NOFOLLOW);
    try {
      const stat = await file.stat();
      const budget = Math.min(maxFileBytes, maxTotalBytes - bytesRead);
      if (!stat.isFile() || stat.size > budget) throw invalid();
      const buffer = Buffer.alloc(stat.size + 1);
      let size = 0;
      while (size < buffer.length) {
        const {bytesRead: count} = await file.read(buffer, size, buffer.length - size);
        if (!count) break;
        size += count;
      }
      if (size !== stat.size) throw invalid();
      const bytes = buffer.subarray(0, size);
      const text = bytes.toString('utf8');
      if (unsafeContent(text)) throw invalid();
      if (path === 'index.html') html = text;
      bytesRead += size;
      artifacts.push({path, bytes: size, sha256: digest(bytes)});
    } finally {
      await file.close();
    }
  }
  for await (const entry of await opendir(dist)) {
    if (entry.name === 'assets' && entry.isDirectory()) {
      for await (const asset of await opendir(join(dist, 'assets'))) {
        if (!/^[A-Za-z0-9_-]+\.(?:js|css)$/.test(asset.name)) throw invalid();
        await inspect('assets/' + asset.name, asset);
      }
    } else {
      if (!required.includes(entry.name)) throw invalid();
      await inspect(entry.name, entry);
    }
  }
  if (!required.every(path => artifacts.some(artifact => artifact.path === path)) ||
      !artifacts.some(({path}) => path.startsWith('assets/') && path.endsWith('.js'))) throw invalid();
  artifacts.sort((a, b) => a.path.localeCompare(b.path, 'en'));
  return {artifacts, html};
}

async function run() {
  const [selection, ...extra] = process.argv.slice(2);
  if (!selection || !isAbsolute(selection) || extra.length) {
    throw Error('Choose a new absolute output path with npm run build:production -- /absolute/output');
  }
  const output = resolve(selection);
  const {engines} = JSON.parse(await readFile(join(web, 'package.json'), 'utf8'));
  if (process.versions.node !== engines.node) throw Error(`KDG requires Node ${engines.node}`);
  const dist = join(output, 'dist');
  process.env.NODE_ENV = 'production';
  const {build} = await import('vite');
  await mkdir(output);
  try {
    await build({
      configFile: join(web, 'shell-build.config.ts'),
      mode: 'kdg-production',
      build: {outDir: dist, emptyOutDir: false},
      logLevel: 'warn',
    });
    const {artifacts, html} = await inventory(dist);
    const [embedded, duplicate] = html.matchAll(/<script id="kdg-local-config" type="application\/json">([\s\S]*?)<\/script>/g);
    if (!embedded || duplicate) throw Error('kdg_public_artifact_invalid');
    const {app_origin, auth_url, org_id} = JSON.parse(embedded[1]);
    await writeFile(join(output, 'artifact.json'), JSON.stringify({
      schema_version: 1,
      environment_kind: 'production',
      public_config: {app_origin, auth_url, org_id, sha256: digest(embedded[1])},
      artifacts,
    }, null, 2) + '\n', {flag: 'wx'});
  } catch (error) {
    await rm(output, {recursive: true, force: true});
    throw error;
  }
  console.log(`KDG frontend artifact ready at ${output}`);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  run().catch(error => {
    console.error(error.message);
    process.exitCode = 1;
  });
}
