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

// Workers can reuse parsed data across requests, but each request must
// own its R2 I/O, including the promises that wait for it.
export function makeReleaseReader(createMcpHandler) {
  let cached;
  function hasThisOrNewer(metadata) {
    return cached && compareRuns(cached.version, metadata) >= 0;
  }
  return async function activeRelease(bucket) {
    if (!bucket) return undefined;
    const previous = cached;
    const result = await bucket.get(key, previous ? { onlyIf: { etagDoesNotMatch: previous.etag } } : undefined);
    if (!result) {
      if (cached === previous) cached = undefined;
      return cached;
    }
    if (!result.body) return cached ?? previous;
    const version = result.customMetadata;
    if (hasThisOrNewer(version)) {
      await result.body.cancel();
      return cached;
    }
    const bytes = new Uint8Array(await result.arrayBuffer());
    // Another request may have finished loading this or a later publication
    // while this request was reading the body.
    if (hasThisOrNewer(version)) return cached;
    const end = bytes.indexOf(10);
    if (end === -1) throw new Error("Invalid stored Wiki release");
    const { mcpData, assets } = decodeRelease(bytes.subarray(end + 1));
    return cached = {
      etag: result.etag, sha: version.sha, version, assets,
      // Blume's search handler holds its own lazy index promise.
      invoke: request => createMcpHandler(mcpData)(request),
    };
  };
}
