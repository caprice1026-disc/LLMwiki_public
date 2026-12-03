import { cp, lstat, mkdir, mkdtemp, readFile, readdir, realpath, rename, rm, writeFile } from "node:fs/promises";
import { basename, dirname, join, resolve, sep } from "node:path";
import { fileURLToPath } from "node:url";
import { parseArgs } from "node:util";
import { rolldown } from "rolldown";

const scripts = dirname(fileURLToPath(import.meta.url));
const root = dirname(scripts);
const { values } = parseArgs({ options: { input: { type: "string" }, output: { type: "string" } } });
if (!values.output) throw new Error("Usage: node scripts/build_sites_worker.mjs --input <build:mcp output> --output <Site dist>");
const input = await realpath(resolve(values.input || join(root, ".generated/mcp")));
const requested = resolve(values.output);
await mkdir(dirname(requested), { recursive: true });
const output = join(await realpath(dirname(requested)), basename(requested));
if (output === input || output.startsWith(input + sep) || input.startsWith(output + sep)) {
  throw new Error("The Sites output and Blume input must be separate directories");
}

const client = join(input, "client");
const { serverInfo } = JSON.parse(await readFile(join(client, ".well-known/mcp/server-card.json"), "utf8"));
const { servers } = JSON.parse(await readFile(join(client, ".well-known/mcp.json"), "utf8"));
if (!servers.some(server => server.transport === "streamable-http" && new URL(server.url).pathname === "/mcp")) {
  throw new Error("Expected a verified Blume build with the /mcp endpoint");
}
const chunks = join(input, "server/chunks");
const snapshots = (await readdir(chunks)).filter(name => /^_blume_mcp-data_[\w-]+\.mjs$/.test(name));
if (snapshots.length !== 1) throw new Error("Expected exactly one Blume MCP data module");
const wrangler = {
  name: "llmwiki-public-blume",
  main: "index.js",
  compatibility_date: "2026-05-15",
  r2_buckets: [{ binding: "BUCKET", bucket_name: "site-creator-r2" }],
  assets: { directory: "../client", binding: "ASSETS", html_handling: "none", run_worker_first: true },
};

// Allow rebuilding only this builder's server/client pair. The Sites workflow
// manages the adjacent .openai directory independently.
await mkdir(output, { recursive: true });
if ((await lstat(output)).isSymbolicLink()) throw new Error("The Sites output cannot be a symlink");
const entries = await readdir(output);
if (entries.some(name => !["server", "client", ".openai"].includes(name))) throw new Error("Use a dedicated Site output directory");
const previous = entries.includes("server") || entries.includes("client");
if (previous) {
  const config = JSON.parse(await readFile(join(output, "server/wrangler.json"), "utf8"));
  if (config.name !== wrangler.name || config.main !== wrangler.main ||
      (await lstat(join(output, "server"))).isSymbolicLink() || (await lstat(join(output, "client"))).isSymbolicLink()) {
    throw new Error("Existing Site output belongs to a different build");
  }
}
const staging = await mkdtemp(join(dirname(output), ".blume-sites-"));
const next = join(staging, "next");
const backup = join(staging, "previous");
let restorePending = false;
try {
  const server = join(next, "server");
  await mkdir(server, { recursive: true });
  const bundle = await rolldown({
    input: join(scripts, "sites_worker.mjs"),
    platform: "browser",
    plugins: [{
      name: "blume-sites",
      resolveId(name) {
        if (name === "virtual:blume-mcp-data") return join(chunks, snapshots[0]);
        if (name === "virtual:blume-server-info") return "\0" + name;
      },
      load(name) {
        if (name === "\0virtual:blume-server-info") return "export const serverInfo = " + JSON.stringify(serverInfo);
      },
    }],
  });
  try {
    const { output: files } = await bundle.write({ file: join(server, "index.js"), format: "esm", minify: true, codeSplitting: false });
    if (files.length !== 1 || files[0].imports?.length || files[0].dynamicImports?.length) {
      throw new Error("Sites requires a self-contained Worker");
    }
  } finally {
    await bundle.close();
  }
  await writeFile(join(server, "wrangler.json"), JSON.stringify(wrangler, null, 2) + "\n");
  // The server bundle contains private runtime metadata. Only the validated
  // client output is copied into the ASSETS binding.
  await cp(client, join(next, "client"), { recursive: true, filter: async path => {
    const stat = await lstat(path);
    if (!stat.isFile() && !stat.isDirectory()) throw new Error("Unexpected entry in Blume client output: " + path);
    return true;
  } });
  if (entries.includes(".openai")) {
    await cp(join(output, ".openai"), join(next, ".openai"), { recursive: true });
  }
  await rename(output, backup);
  restorePending = true;
  try {
    await rename(next, output);
  } catch (error) {
    await rename(backup, output);
    restorePending = false;
    throw error;
  }
  restorePending = false;
  console.log("Built Blume Worker and public assets in", output);
} finally {
  if (restorePending) console.error("Previous output retained for recovery at", backup);
  else await rm(staging, { recursive: true, force: true });
}
