import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { isAbsolute, join } from "node:path";
import { parseArgs } from "node:util";
import { Client } from "@modelcontextprotocol/sdk/client/index.js";
import { StreamableHTTPClientTransport } from "@modelcontextprotocol/sdk/client/streamableHttp.js";

async function anonymousFetch(url, options = {}) {
  const timeout = AbortSignal.timeout(20000);
  const signal = options.signal ? AbortSignal.any([timeout, options.signal]) : timeout;
  const response = await fetch(url, { ...options, signal, credentials: "omit", redirect: "manual" });
  const path = new URL(url).pathname;
  if (response.status >= 300 && response.status < 400) {
    const target = new URL(response.headers.get("location") || path, url);
    throw new Error(`${path} returned HTTP ${response.status}, redirecting to ${target.origin}${target.pathname}`);
  }
  if (response.status === 401 || response.status === 403) {
    throw new Error(`${path} denied anonymous access (HTTP ${response.status})`);
  }
  return response;
}

function markdownPath(route) {
  return route === "/" ? "/index.md" : route + ".md";
}

async function verifyWeb(site, input, sample) {
  async function get(path, accept) {
    const response = await anonymousFetch(new URL(path, site), { headers: { Accept: accept } });
    assert.ok(response.ok, `${path} returned HTTP ${response.status}`);
    return response.text();
  }
  const html = await get("/", "text/html");
  const builtHome = await readFile(join(input, "client", "index.html"), "utf8");
  const heading = builtHome.match(/<h1\b[^>]*>[\s\S]*?<\/h1>/i)?.[0];
  assert.ok(heading && html.includes(heading), "The anonymous HTML does not contain the Wiki home heading");
  const index = await get("/llms.txt", "text/plain");
  const builtIndex = await readFile(join(input, "client", "llms.txt"), "utf8");
  assert.ok(index === builtIndex, "/llms.txt differs from the canonical build");
  const mirror = markdownPath(sample.route);
  const markdown = await get(mirror, "text/markdown");
  assert.ok(markdown === await readFile(join(input, "client", mirror.slice(1)), "utf8"), `Markdown differs at ${mirror}`);
  console.log(`PASS anonymous web: Wiki HTML, /llms.txt and ${mirror}`);
}

async function discover(endpoint) {
  const protocol = "2026-07-28";
  const response = await anonymousFetch(endpoint, {
    method: "POST",
    headers: {
      "Content-Type": "application/json", Accept: "application/json, text/event-stream",
      "MCP-Protocol-Version": protocol, "MCP-Method": "server/discover",
    },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "server/discover", params: { _meta: {
      "io.modelcontextprotocol/protocolVersion": protocol,
      "io.modelcontextprotocol/clientInfo": { name: "sites-wiki-check", version: "1" },
      "io.modelcontextprotocol/clientCapabilities": {},
    } } }),
  });
  if (!response.headers.get("content-type")?.toLowerCase().includes("json")) {
    throw new Error(`/mcp discovery returned HTTP ${response.status} with ${response.headers.get("content-type") || "no media type"}`);
  }
  const envelope = await response.json();
  if (!response.ok || envelope.error) {
    console.warn(`MCP ${protocol} discovery unavailable (HTTP ${response.status}, RPC ${envelope.error?.code ?? "unknown"}); checking SDK transport`);
    return;
  }
  assert.ok(envelope.result?.supportedVersions?.includes(protocol) && envelope.result.capabilities?.tools,
    "MCP discovery response is missing its version or tools capability");
  console.log(`PASS MCP ${protocol} discovery`);
}

async function verifyMcp(site, input, pages, sample, canonical) {
  const endpoint = new URL("/mcp", site);
  await discover(endpoint);
  const client = new Client({ name: "sites-wiki-check", version: "1" });
  try {
    await client.connect(new StreamableHTTPClientTransport(endpoint, { fetch: anonymousFetch }));
    const tools = await client.listTools();
    assert.deepEqual(tools.tools.map(tool => tool.name).sort(), ["get_navigation", "get_page", "list_pages", "search_docs"]);
    async function call(name, args = {}) {
      const result = await client.callTool({ name, arguments: args });
      assert.ok(!result.isError && result.content[0]?.type === "text", `MCP tool failed: ${name}`);
      return result.content[0].text;
    }
    const routes = pages.map(page => page.route).sort();
    const list = JSON.parse(await call("list_pages"));
    assert.deepEqual(list.map(item => item.route).sort(), routes);
    assert.ok(Array.isArray(JSON.parse(await call("get_navigation")).sidebar), "Invalid MCP navigation");
    const hits = JSON.parse(await call("search_docs", { query: sample.title.match(/[A-Za-z][A-Za-z0-9-]{2,}/)?.[0] ?? sample.title }));
    assert.ok(hits.length && routes.includes(hits[0].route), "Search returned no readable article");
    const { resources } = await client.listResources();
    assert.deepEqual(resources.map(resource => resource.uri).sort(), routes.map(route => new URL(route, canonical).href).sort());
    for (const resource of resources) {
      const route = new URL(resource.uri).pathname;
      const expected = await readFile(join(input, "client", markdownPath(route).slice(1)), "utf8");
      const result = await client.readResource({ uri: resource.uri });
      assert.ok(result.contents[0]?.text === expected, `Resource differs at ${route}`);
      assert.ok(await call("get_page", { route }) === expected, `get_page differs at ${route}`);
    }
    console.log(`PASS anonymous MCP: search found ${hits[0].route}; all four tools and ${resources.length} articles matched`);
  } finally {
    await client.close();
  }
}

async function main() {
  const { values } = parseArgs({ options: { site: { type: "string" }, input: { type: "string" }, only: { type: "string" } } });
  assert.ok(values.site && values.input && isAbsolute(values.input) && [undefined, "web", "mcp"].includes(values.only),
    "Usage: node scripts/verify_sites.mjs --site <origin> --input <absolute build:mcp output> [--only web|mcp]");
  const site = new URL(values.site);
  const loopback = ["127.0.0.1", "localhost", "[::1]"].includes(site.hostname);
  assert.ok(site.href === site.origin + "/" && (site.protocol === "https:" || (loopback && site.protocol === "http:")),
    "Use an HTTPS origin or loopback HTTP origin without a path, query or credentials");
  const { pages } = JSON.parse(await readFile(values.input + ".manifest.json", "utf8"));
  const discovery = JSON.parse(await readFile(join(values.input, "client/.well-known/mcp.json"), "utf8"));
  const canonical = new URL(discovery.servers.find(server => server.transport === "streamable-http").url);
  assert.ok(loopback || site.origin === canonical.origin, "Build with --site set to the hosted origin before verifying");
  const sample = pages.find(page => page.route !== "/" && /[A-Za-z]{3,}/.test(page.title)) ?? pages[0];
  const checks = {
    web: () => verifyWeb(site, values.input, sample),
    mcp: () => verifyMcp(site, values.input, pages, sample, canonical),
  };
  for (const [surface, check] of Object.entries(checks)) {
    if (values.only && values.only !== surface) continue;
    try {
      await check();
    } catch (error) {
      console.error(`FAIL anonymous ${surface}: ${error.message}`);
      process.exitCode = 1;
    }
  }
}

main().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
