// @modelcontextprotocol/sdk 1.29.0; pass the installed secmind-mcp executable.
import {Client} from '@modelcontextprotocol/sdk/client/index.js';
import {StdioClientTransport} from '@modelcontextprotocol/sdk/client/stdio.js';
import assert from 'node:assert/strict';
const client = new Client({name:'secmind-sample',version:'1'});
const transport = new StdioClientTransport({command:process.argv[2], env:{
  SECMIND_MCP_ALLOWED_TOOLS:'search_skills,load_skill',
  SECMIND_ALLOWED_CAPABILITIES:'layer:skill,skill:ai-asset-protection'
}});
try {
  await client.connect(transport);
  await client.listTools();
  const hits = await client.callTool({name:'search_skills',arguments:{loadable_only:true}});
  assert.deepEqual(hits.structuredContent.items.map(i=>i.name), ['ai-asset-protection']);
  const doc = await client.callTool({name:'load_skill',arguments:{name:'ai-asset-protection'}});
  console.log(doc.structuredContent.id,doc.structuredContent.sha256);
} finally { await client.close(); }
