import * as ort from './browser/node_modules/onnxruntime-web/dist/ort.wasm.min.mjs';

const result = document.getElementById('result');
try {
  ort.env.wasm.numThreads = 1;
  ort.env.wasm.wasmPaths = new URL('./browser/node_modules/onnxruntime-web/dist/', import.meta.url).href;
  const raw = await (await fetch('./browser-input.json')).json();
  const inputs = Object.fromEntries(Object.entries(raw).map(([key, value]) =>
    [key, new ort.Tensor('int64', BigInt64Array.from(value, BigInt), [1, value.length])]));
  const start = performance.now();
  const session = await ort.InferenceSession.create('./embedding/model_quantized.onnx', { executionProviders: ['wasm'] });
  const initializationMs = performance.now() - start;
  await session.run(inputs);
  const warmMs = [];
  let dimensions;
  for (let i = 0; i < 12; i++) {
    const before = performance.now();
    const output = await session.run(inputs);
    warmMs.push(performance.now() - before);
    dimensions = Object.values(output)[0].dims;
  }
  warmMs.sort((a, b) => a-b);
  result.textContent = JSON.stringify({ initializationMs, warmP50Ms: warmMs[6], warmP95Ms: warmMs[11], dimensions });
} catch (error) {
  result.textContent = JSON.stringify({ error: error.message });
}
