import { mkdir, mkdtemp, readFile, readdir, rename, rm, writeFile } from "node:fs/promises";
import { dirname, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { parseArgs } from "node:util";
import { decodeRelease, encodeRelease, MAX_RELEASE_BYTES } from "./release_pack.mjs";

const { values } = parseArgs({ options: { input: { type: "string" }, output: { type: "string" } } });
if (!values.input || !values.output) throw new Error("Usage: node scripts/build_release.mjs --input <Blume MCP build> --output <release file>");
const input = resolve(values.input);
const output = resolve(values.output);

// Read the pinned Blume build's data module at build time. Only its data
// export, serialized as JSON, is ever passed to the running Worker.
const chunks = join(input, "server", "chunks");
const names = (await readdir(chunks)).filter(name => /^_blume_mcp-data_[\w-]+\.mjs$/.test(name));
if (names.length !== 1) throw new Error("Expected one generated Blume MCP data chunk");
const snapshotModule = await import(pathToFileURL(join(chunks, names[0])).href);
const snapshots = Object.values(snapshotModule).filter(value => Array.isArray(value?.routes) && value.pages);
if (snapshots.length !== 1) throw new Error("Expected one Blume MCP snapshot");
const [snapshot] = snapshots;

const client = join(input, "client");
const files = [];
let totalBytes = 0;
async function collect(directory, prefix) {
  for (const entry of (await readdir(directory, { withFileTypes: true })).sort((a, b) => a.name < b.name ? -1 : a.name > b.name ? 1 : 0)) {
    const path = join(directory, entry.name);
    const publicPath = prefix + "/" + entry.name;
    if (entry.isDirectory()) await collect(path, publicPath);
    else if (entry.isFile()) {
      const data = await readFile(path);
      totalBytes += data.length;
      if (totalBytes > MAX_RELEASE_BYTES) throw new Error("Client assets exceed the release size limit");
      files.push([publicPath, data]);
    } else throw new Error("Unexpected entry in Blume client build: " + publicPath);
  }
}
await collect(client, "");
const assets = new Map(files);
const { pages } = JSON.parse(await readFile(input + ".manifest.json", "utf8"));
const routes = pages.map(page => page.route).sort();
const liveRoutes = snapshot.routes.map(page => page.route).sort();
if (routes.length === 0 || JSON.stringify(routes) !== JSON.stringify(liveRoutes) ||
    JSON.stringify(routes) !== JSON.stringify(Object.keys(snapshot.pages).sort())) {
  throw new Error("MCP page list differs from the validated Wiki manifest");
}
const discovery = JSON.parse(assets.get("/.well-known/mcp.json")?.toString("utf8") || "null");
if (!discovery?.servers?.some(server => server.transport === "streamable-http" && server.url === new URL("/mcp", snapshot.site).href)) {
  throw new Error("MCP discovery does not match the build's origin");
}
for (const route of routes) {
  const mirror = (route === "/" ? "/index" : route) + ".md";
  if (!assets.get(mirror)?.equals(Buffer.from(snapshot.pages[route], "utf8"))) {
    throw new Error("MCP Markdown differs from site asset: " + mirror);
  }
}
const packed = encodeRelease(snapshot, files);
decodeRelease(packed);
await mkdir(dirname(output), { recursive: true });
const staging = await mkdtemp(join(dirname(output), ".wiki-release-"));
try {
  await writeFile(join(staging, "release.bin"), packed);
  await rename(join(staging, "release.bin"), output);
} finally {
  await rm(staging, { recursive: true, force: true });
}
console.log(`Packed ${routes.length} Wiki articles and ${files.length} assets (${packed.length} bytes).`);
