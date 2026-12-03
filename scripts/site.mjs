import { execFileSync, spawn } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, readFileSync, realpathSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { dirname, join, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { randomUUID } from "node:crypto";
import { parseArgs } from "node:util";
import assert from "node:assert/strict";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const python = process.env.WIKI_PYTHON || "python";
const { positionals, values } = parseArgs({ allowPositionals: true, options: {
  site: { type: "string" }, source: { type: "string" }, port: { type: "string" },
  mcp: { type: "boolean", default: false },
  output: { type: "string" },
} });
const command = positionals[0];
const port = values.port || (values.mcp ? "4322" : "4321");
const output = resolve(root, values.output || (values.mcp ? ".generated/mcp" : "dist"));
const manifestPath = output === join(root, "dist") ? join(root, ".generated/site-manifest.json") : output + ".manifest.json";
const env = { ...process.env, PATH: dirname(process.execPath) + sepForPath() + process.env.PATH,
  PYTHONIOENCODING: "utf-8", PYTHONDONTWRITEBYTECODE: "1", WIKI_NODE: process.execPath };
function sepForPath() { return process.platform === "win32" ? ";" : ":"; }
function pythonRun(args, capture = false) {
  return execFileSync(python, ["-X", "utf8", "-B", ...args], { cwd: root, env, stdio: capture ? "pipe" : "inherit", encoding: "utf8" });
}
function removeOwned(path) {
  const full = resolve(path);
  if (full !== join(root, "dist") && !full.startsWith(join(root, ".generated") + sep)) throw new Error("unsafe generated path");
  if (existsSync(full) && realpathSync(full) !== full) throw new Error("generated output must not be a symlink");
  rmSync(full, { recursive: true, force: true });
}
function verify(dist, manifest) {
  for (const name of ["index.html", "index.md", "llms.txt", "llms-full.txt", "api/docs/pages.json"]) {
    if (!existsSync(join(dist, name))) throw new Error("missing static artifact: " + name);
  }
  const full = readFileSync(join(dist, "llms-full.txt"), "utf8");
  for (const page of manifest.pages) {
    const route = page.route.replace(/^\//, "");
    const html = readFileSync(join(dist, route, "index.html"), "utf8");
    const md = readFileSync(join(dist, route ? route + ".md" : "index.md"), "utf8");
    const escapedTitle = page.title.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;").replaceAll("'", "&#39;");
    if (!(html.includes(page.title) || html.includes(escapedTitle)) || !(md.includes(page.title) || md.includes(JSON.stringify(page.title))) || !full.includes(page.title)) {
      throw new Error("page missing from HTML/Markdown/llms-full: " + page.source);
    }
    if ((html.match(/<h1(?:\s|>)/g) || []).length !== 1) throw new Error("expected a single page heading: " + page.source);
  }
  for (const name of manifest.assets) if (!existsSync(join(dist, name))) throw new Error("missing asset: " + name);
  // Check the generated shell too, including 404.html. The origin only matters
  // while filling missing links, which verification rejects without writing.
  pythonRun(["scripts/public_html.py", "--directory", dist, "--site", "https://verify.invalid", "--check"]);
  console.log(`Verified static HTML, Markdown and LLM artifacts for ${manifest.pages.length} page(s).`);
}
async function verifyMcp(clientDir, manifest) {
  const { Client } = await import("@modelcontextprotocol/sdk/client/index.js");
  const { StreamableHTTPClientTransport } = await import("@modelcontextprotocol/sdk/client/streamableHttp.js");
  const client = new Client({ name: "wiki-verification", version: "1" });
  const endpoint = new URL(`http://127.0.0.1:${port}/mcp`);
  await client.connect(new StreamableHTTPClientTransport(endpoint));
  try {
    async function call(name, args = {}) {
      const result = await client.callTool({ name, arguments: args });
      assert.ok(!result.isError, `MCP tool failed: ${name}`);
      return result.content[0].text;
    }
    const { tools } = await client.listTools();
    assert.deepEqual(tools.map(tool => tool.name).sort(), ["get_navigation", "get_page", "list_pages", "search_docs"]);
    const routes = manifest.pages.map(page => page.route).sort();
    const pages = JSON.parse(await call("list_pages"));
    assert.deepEqual(pages.map(page => page.route).sort(), routes);
    const { resources } = await client.listResources();
    assert.deepEqual(resources.map(resource => new URL(resource.uri).pathname).sort(), routes);
    for (const resource of resources) {
      const route = new URL(resource.uri).pathname;
      const file = (route === "/" ? "index" : route.slice(1)) + ".md";
      const markdown = readFileSync(join(clientDir, file), "utf8");
      const { contents } = await client.readResource({ uri: resource.uri });
      assert.equal(contents[0].text, markdown, resource.uri);
      assert.equal(await call("get_page", { route }), markdown, route);
    }
    assert.ok(Array.isArray(JSON.parse(await call("get_navigation")).sidebar));
    assert.ok(Array.isArray(JSON.parse(await call("search_docs", { query: pages[0].title }))));
    console.log(`Verified MCP tools and Markdown resources for ${pages.length} page(s).`);
  } finally {
    await client.close();
  }
}
try {
  if (values.mcp && output === join(root, "dist")) throw new Error("MCP server builds require a separate output directory under .generated");
  if (command === "build") {
    const [major, minor, patch] = process.versions.node.split(".").map(Number);
    if (major < 22 || (major === 22 && (minor < 23 || (minor === 23 && patch < 4)))) throw new Error("Node.js >=22.23.4 is required");
    const site = new URL(values.site || process.env.WIKI_SITE_URL || `http://127.0.0.1:${port}`);
    if (!/^https?:$/.test(site.protocol) || site.username || site.password || site.search || site.hash || site.pathname !== "/") throw new Error("site must be an HTTP(S) origin without credentials or a path");
    const build = join(root, ".generated", "public-build-" + randomUUID());
    const manifest = JSON.parse(pythonRun(["scripts/public_site.py", "--root", resolve(values.source || root), "--output", build], true));
    copyFileSync(join(root, "blume.config.ts"), join(build, "blume.config.ts"));
    writeFileSync(join(build, "package.json"), JSON.stringify({ private: true, type: "module" }));
    execFileSync(process.execPath, [join(root, "node_modules/blume/bin/blume.mjs"), "build"], {
      cwd: build, env: { ...env, WIKI_PREPARED: "1", WIKI_BUILD_MCP: values.mcp ? "1" : "0", WIKI_SITE_URL: site.origin }, stdio: "inherit",
    });
    const artifacts = join(build, "dist");
    const client = values.mcp ? join(artifacts, "client") : artifacts;
    pythonRun(["scripts/public_html.py", "--directory", client, "--site", site.origin]);
    verify(client, manifest);
    if (values.mcp) {
      const discovery = JSON.parse(readFileSync(join(client, ".well-known/mcp.json"), "utf8"));
      if (!existsSync(join(artifacts, "server/entry.mjs")) ||
          !discovery.servers.some(server => server.transport === "streamable-http" && server.url === site.origin + "/mcp")) {
        throw new Error("Blume MCP server entry or discovery endpoint is missing");
      }
    }
    removeOwned(output);
    mkdirSync(dirname(output), { recursive: true });
    renameSync(artifacts, output);
    writeFileSync(manifestPath, JSON.stringify(manifest, null, 2));
    removeOwned(build);
    console.log(`Built ${output} from the validated Public Wiki export.`);
  } else if (command === "preview") {
    const entry = join(output, "server/entry.mjs");
    if (!existsSync(values.mcp ? entry : join(output, "index.html"))) {
      throw new Error(`Run npm run build${values.mcp ? ":mcp" : ""} first`);
    }
    const server = values.mcp
      ? spawn(process.execPath, [entry], { cwd: root, env: { ...env, HOST: "127.0.0.1", PORT: port }, stdio: "inherit" })
      : spawn(python, [join(root, "scripts/serve_public.py"), "--port", port, "--directory", output], { cwd: root, env, stdio: "inherit" });
    console.log(`Public Wiki preview: http://127.0.0.1:${port}/${values.mcp ? "mcp" : ""}`);
    server.on("exit", code => { process.exitCode = code || 0; });
    for (const signal of ["SIGINT", "SIGTERM"]) process.on(signal, () => server.kill(signal));
  } else if (command === "verify") {
    const clientDir = values.mcp ? join(output, "client") : output;
    const manifest = JSON.parse(readFileSync(manifestPath, "utf8"));
    verify(clientDir, manifest);
    if (values.mcp) await verifyMcp(clientDir, manifest);
  } else if (command === "test") {
    env.RUN_SITE_INTEGRATION = "1";
    pythonRun(["-m", "unittest", "discover", "-s", "tests", "-p", "test_public_site.py", "-v"]);
  } else throw new Error("Usage: npm run build | preview | verify");
} catch (error) {
  console.error(error.message);
  process.exitCode = 1;
}
