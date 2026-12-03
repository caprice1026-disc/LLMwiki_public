import { decodeRelease } from "./release_pack.mjs";

const key = "wiki/active-v1";
const empty = { sha: null, runNumber: null, runId: null, runAttempt: null };
export const releaseJson = (data, status = 200) => Response.json(data, { status, headers: { "Cache-Control": "no-store" } });

export async function releaseStatus(bucket) {
  return (await bucket.head(key))?.customMetadata ?? empty;
}

function compareRuns(next, current) {
  if (!current) return 1;
  for (const field of ["runNumber", "runAttempt"]) {
    if (BigInt(next[field]) !== BigInt(current[field])) return BigInt(next[field]) > BigInt(current[field]) ? 1 : -1;
  }
  return 0;
}

export async function publishRelease(bucket, version, bytes) {
  // The prefix also changes the object ETag on pushes with identical site data.
  const prefix = new TextEncoder().encode(version.runId + "/" + version.runAttempt + "\n");
  const objectBytes = new Uint8Array(prefix.length + bytes.length);
  objectBytes.set(prefix);
  objectBytes.set(bytes, prefix.length);
  for (let retry = 0; retry < 3; retry++) {
    const current = await bucket.head(key);
    const order = compareRuns(version, current?.customMetadata);
    if (order < 0) return releaseJson(current.customMetadata, 409);
    if (!order) {
      const same = current.customMetadata.sha === version.sha && current.customMetadata.runId === version.runId;
      return releaseJson(current.customMetadata, same ? 200 : 409);
    }
    const saved = await bucket.put(key, objectBytes, {
      customMetadata: version,
      onlyIf: current ? { etagMatches: current.etag } : { etagDoesNotMatch: "*" },
    });
    if (saved) return releaseJson(version);
  }
  return releaseJson({ error: "Concurrent Wiki publication. Retry this upload." }, 503);
}

// R2's conditional GET reuses the parsed release in a warm isolate. Each
// request checks the active object; concurrent reads can share that check.
export function makeReleaseReader(createMcpHandler) {
  let cached;
  let pending;
  async function read(bucket) {
    const result = await bucket.get(key, cached ? { onlyIf: { etagDoesNotMatch: cached.etag } } : undefined);
    if (!result) return cached = undefined;
    if (!result.body) return cached;
    const bytes = new Uint8Array(await result.arrayBuffer());
    const end = bytes.indexOf(10);
    if (end === -1) throw new Error("Invalid stored Wiki release");
    const { mcpData, assets } = decodeRelease(bytes.subarray(end + 1));
    return cached = { etag: result.etag, sha: result.customMetadata.sha, assets, invoke: createMcpHandler(mcpData) };
  }
  return function activeRelease(bucket) {
    if (!bucket) return undefined;
    if (!pending) pending = read(bucket).finally(() => { pending = undefined; });
    return pending;
  };
}
