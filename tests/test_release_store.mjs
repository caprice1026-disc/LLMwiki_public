import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import test from "node:test";
import { encodeRelease } from "../scripts/release_pack.mjs";
import { makeReleaseReader, publishRelease } from "../scripts/release_store.mjs";

// R2 returns null for failed conditional puts and metadata without a body
// for a conditional GET whose stored ETag is unchanged.
class Bucket {
  objects = new Map();
  writes = 0;
  conflicts = 0;

  async head(key) {
    return this.objects.get(key)?.metadata ?? null;
  }
  async put(key, bytes, { onlyIf, customMetadata }) {
    const current = this.objects.get(key);
    const matches = current ? onlyIf.etagMatches === current.metadata.etag : onlyIf.etagDoesNotMatch === "*";
    if (!matches) {
      this.conflicts++;
      return null;
    }
    const etag = createHash("sha256").update(bytes).digest("hex");
    const metadata = { etag, customMetadata };
    this.objects.set(key, { metadata, bytes: Uint8Array.from(bytes) });
    this.writes++;
    return metadata;
  }
  async get(key, options) {
    const row = this.objects.get(key);
    if (!row) return null;
    if (options?.onlyIf.etagDoesNotMatch === row.metadata.etag) return row.metadata;
    return { ...row.metadata, body: true, arrayBuffer: () => row.bytes.slice().buffer };
  }
}

function version(number, attempt = 1) {
  return { sha: String(number).padStart(40, "a"), runId: String(number + 1000), runNumber: String(number), runAttempt: String(attempt) };
}

const origin = "https://wiki.example.org";
function pack(article) {
  const route = "/" + article;
  const pages = { "/": "# Wiki", [route]: "# " + article };
  const data = { site: origin, pages, routes: Object.keys(pages).map(route => ({ route })), documents: [], navigation: {} };
  const enc = new TextEncoder();
  return encodeRelease(data, [["/index.html", enc.encode("Wiki")], ["/llms.txt", enc.encode(route)], [route + ".md", enc.encode(pages[route])]]);
}
const pageReader = data => route => data.pages[route];

test("an unpublished bucket or missing binding returns no dynamic release", async () => {
  const read = makeReleaseReader(pageReader);
  assert.equal(await read(undefined), undefined);
  assert.equal(await read(new Bucket()), undefined);
});

test("successive pushes with byte-identical builds have distinct ETags; retries never replace a successful attempt", async () => {
  const bucket = new Bucket();
  const read = makeReleaseReader(pageReader);
  const bytes = pack("same");
  const older = version(98);
  const newer = version(99);
  assert.equal((await publishRelease(bucket, older, bytes)).status, 200);
  const first = await read(bucket);
  assert.equal((await publishRelease(bucket, newer, bytes)).status, 200);
  const second = await read(bucket);
  assert.notEqual(first.etag, second.etag);
  assert.equal(second.sha, newer.sha);
  assert.equal(await read(bucket), second);
  const replay = await publishRelease(bucket, newer, bytes);
  assert.equal(replay.status, 200);
  assert.deepEqual(await replay.json(), newer);
  assert.equal(bucket.writes, 2);
  assert.equal((await publishRelease(bucket, { ...newer, sha: older.sha }, bytes)).status, 409);
  assert.equal((await publishRelease(bucket, older, bytes)).status, 409);
  assert.equal(await read(bucket), second);
});

test("concurrent pushes, reordered deliveries and reruns keep the newest complete snapshot", async () => {
  for (const sequence of [[99, 100], [100, 99]]) {
    const bucket = new Bucket();
    const read = makeReleaseReader(pageReader);
    const attempts = sequence.map(run => publishRelease(bucket, version(run), pack("run-" + run)));
    const results = await Promise.all(attempts);
    assert.equal(results[sequence.indexOf(100)].status, 200);
    assert.equal(results[sequence.indexOf(99)].status, sequence[0] === 99 ? 200 : 409);
    assert.equal(bucket.conflicts, 1);
    const winner = await read(bucket);
    assert.equal(winner.sha, version(100).sha);
    assert.equal(winner.invoke("/run-100"), "# run-100");
    const rerun = version(100, 2);
    const reply = await publishRelease(bucket, rerun, pack("rerun"));
    assert.deepEqual(await reply.json(), rerun);
    assert.equal((await publishRelease(bucket, version(100), pack("run-100"))).status, 409);
    assert.equal((await read(bucket)).invoke("/rerun"), "# rerun");
  }
});

test("the same read switches web and MCP including removal of a previous article", async () => {
  const bucket = new Bucket();
  const read = makeReleaseReader(pageReader);
  await publishRelease(bucket, version(1), pack("before"));
  const before = await read(bucket);
  assert.equal(before.invoke("/before"), "# before");
  assert.equal(await (await before.assets.fetch(new Request(origin + "/before.md"))).text(), "# before");
  await publishRelease(bucket, version(2), pack("after"));
  const [after, simultaneous] = await Promise.all([read(bucket), read(bucket)]);
  assert.equal(after, simultaneous);
  assert.equal(after.invoke("/after"), "# after");
  assert.equal(await (await after.assets.fetch(new Request(origin + "/after.md"))).text(), "# after");
  assert.equal(after.invoke("/before"), undefined);
  assert.equal((await after.assets.fetch(new Request(origin + "/before.md"))).status, 404);
});
