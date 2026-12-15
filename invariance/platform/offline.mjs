// Entrypoint for a reviewed air-gap container. The operator supplies the runtime and weights.
import { createHash } from 'node:crypto';
import { createReadStream } from 'node:fs';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { setTimeout as delay } from 'node:timers/promises';
import { fileURLToPath } from 'node:url';

const [serverPath, weights, worlds, output, model, revision, sha, ...extra] = process.argv.slice(2);
if (!serverPath || !weights || !worlds || !output || !model || !revision ||
    !/^[0-9a-f]{64}$/.test(sha ?? '') || extra.length || process.getuid?.() === 0) {
  throw Error('Non-root usage: offline.mjs LLAMA_SERVER WEIGHTS WORLDS NEW_OUTPUT MODEL REVISION MODEL_SHA');
}
const digest = createHash('sha256');
for await (const chunk of createReadStream(weights)) digest.update(chunk);
if (digest.digest('hex') !== sha) throw Error('Weights SHA-256 mismatch.');
const port = 18241;
const root = `http://127.0.0.1:${port}`;
const env = { PATH: process.env.PATH ?? '/usr/bin:/bin', LD_LIBRARY_PATH: process.env.LD_LIBRARY_PATH ?? '' };
const server = spawn(serverPath, ['-m', weights, '--host', '127.0.0.1', '--port', String(port),
  '-t', '1', '-tb', '1', '-c', '2048', '-np', '1', '--offline'], { env, stdio: ['ignore', 'ignore', 'inherit'] });
const exited = once(server, 'exit');
try {
  let ready = false;
  for (let i = 0; i < 60; i++) {
    if (server.exitCode !== null) throw Error(`Inference server exited: ${server.exitCode}`);
    const response = await fetch(`${root}/health`, {
      redirect: 'error', signal: AbortSignal.timeout(1000),
    }).catch(() => null);
    if (response?.ok) {
      ready = true;
      break;
    }
    await delay(500);
  }
  if (!ready) throw Error('Offline inference server failed to become ready.');
  const cli = fileURLToPath(new URL('./cli.mjs', import.meta.url));
  const runner = spawn(process.execPath, [cli, 'model', worlds, output, `${root}/v1/chat/completions`,
    model, revision, sha, 'offline launcher; verify image and inference runtime separately'], {
    env, stdio: ['ignore', 'inherit', 'inherit'],
  });
  const [status] = await once(runner, 'exit');
  if (status !== 0) throw Error(`Offline experiment failed: ${status}`);
} finally {
  server.kill();
  await exited;
}
