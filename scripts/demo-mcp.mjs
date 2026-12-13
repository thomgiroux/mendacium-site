import { fileURLToPath } from 'node:url';
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';

const client = new Client({ name: 'mendacium-demo-client', version: '0.1.0' });
const server = fileURLToPath(new URL('../mcp/server.mjs', import.meta.url));
await client.connect(new StdioClientTransport({ command: process.execPath, args: [server], stderr: 'inherit' }));

async function call(name, args = {}) {
  const result = await client.callTool({ name, arguments: args });
  if (result.isError) throw new Error(JSON.stringify(result.content));
  return result.structuredContent.data;
}
try {
  const { tools } = await client.listTools();
  const examples = await call('search_annotated_examples', { tactic: 'appeal_to_fear', limit: 1 });
  const audit = await call('get_provenance_audit', { dataset: 'LeTG/congress-psyop-dataset' });
  const analysis = await call('analyze_text', { text: 'You are either with us or against us.' });
  console.log(JSON.stringify({
    server: client.getServerVersion(), tools: tools.map(tool => tool.name),
    sourceIndex: { status: examples.status, examples: examples.total },
    publication: audit.remediation.publication,
    analysis: { sentinelVersion: analysis.sentinelVersion, firstLabel: analysis.findings[0]?.label,
      evaluation: analysis.evaluation },
  }, null, 2));
} finally {
  await client.close();
}
