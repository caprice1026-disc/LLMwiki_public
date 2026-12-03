import assert from "node:assert/strict";
import test from "node:test";
import { decodeRelease, encodeRelease } from "../scripts/release_pack.mjs";

const origin = "https://example.org";
const snapshot = { site: origin, pages: { "/": "# 入口" }, routes: [{ route: "/" }], documents: [], navigation: { sidebar: [] } };
const enc = new TextEncoder();
const base = [["/index.html", enc.encode("<h1>入口</h1>")], ["/llms.txt", enc.encode("pages")]];
const req = (path, method = "GET") => new Request(origin + path, { method });

test("prefixed record preserves exact UTF-8, binary assets, and MCP data", async () => {
  const image = new Uint8Array([0, 255, 53, 2]);
  const bytes = encodeRelease(snapshot, [...base, ["/assets/絵.png", image], ["/index.md", enc.encode("# 入口")]]);
  const stored = new Uint8Array(bytes.length + 12);
  stored.set(bytes, 11);
  const { mcpData, assets } = decodeRelease(stored.subarray(11, -1));
  assert.deepEqual(mcpData, snapshot);
  assert.equal(await (await assets.fetch(req("/index.md"))).text(), mcpData.pages["/"]);
  const binary = await assets.fetch(req("/assets/" + encodeURIComponent("絵") + ".png"));
  assert.equal(binary.headers.get("content-type"), "image/png");
  assert.deepEqual(new Uint8Array(await binary.arrayBuffer()), image);
  const head = await assets.fetch(req("/index.html", "HEAD"));
  assert.equal(await head.text(), "");
  assert.equal(head.headers.get("content-length"), String(base[0][1].length));
});

test("replacing the release removes retired routes; discovery retains its MIME type", async () => {
  const { assets } = decodeRelease(encodeRelease(snapshot, [...base, ["/.well-known/api-catalog", enc.encode("{}")]]).buffer);
  assert.equal((await assets.fetch(req("/old.md"))).status, 404);
  assert.equal((await assets.fetch(req("/.well-known/api-catalog"))).headers.get("content-type"), "application/linkset+json");
});

test("reject incomplete, overlapping-path or hidden-file packages before serving", () => {
  const packed = encodeRelease(snapshot, base);
  assert.throws(() => decodeRelease(packed.subarray(0, -1)), /Invalid file entry/);
  assert.throws(() => decodeRelease(encodeRelease(snapshot, [...base, base[0]])), /Invalid file entry/);
  assert.throws(() => decodeRelease(encodeRelease(snapshot, [...base, ["/.git/config", enc.encode("x")]])), /Invalid file entry/);
});
