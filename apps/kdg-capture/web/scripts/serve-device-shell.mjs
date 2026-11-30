import { readFileSync } from 'node:fs';
import { isAbsolute } from 'node:path';
import { createLocalShellServer } from './serve-local-shell.mjs';
import { privateDeviceOrigin } from './device-auth-relay.mjs';

try {
  if (process.argv.length !== 3 || !isAbsolute(process.argv[2])) throw Error();
  const input = JSON.parse(readFileSync(process.argv[2], 'utf8'));
  if (Object.keys(input).sort().join(',') !== 'authUpstream,cert,configFile,dist,key,listen,origin') throw Error();
  const selected = privateDeviceOrigin(input.origin);
  if (input.listen !== '127.0.0.1') privateDeviceOrigin(`https://${input.listen}:8443`);
  const server = createLocalShellServer({
    dist: input.dist,
    configFile: input.configFile,
    device: {
      origin: selected.origin,
      authUpstream: input.authUpstream,
      cert: readFileSync(input.cert),
      key: readFileSync(input.key),
    },
  });
  server.on('error', () => {
    console.error('kdg_device_shell_failed');
    process.exitCode = 1;
  });
  server.listen(8443, input.listen, () => console.log(JSON.stringify({ origin: selected.origin, listen: input.listen })));
  let stopping = false;
  const stop = () => {
    if (stopping) return;
    stopping = true;
    server.close();
    const deadline = setTimeout(() => server.closeAllConnections(), 8000);
    deadline.unref();
    server.once('close', () => clearTimeout(deadline));
  };
  process.once('SIGTERM', stop);
  process.once('SIGINT', stop);
} catch {
  console.error('kdg_device_shell_configuration_invalid');
  process.exitCode = 1;
}
