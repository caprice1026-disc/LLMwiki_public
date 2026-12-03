// One object holds both the Blume MCP data and every file used by its site.
// Format: 8-byte magic, big-endian uint32 index length, UTF-8 JSON index,
// UTF-8 MCP JSON, then client files concatenated in index order.
export const MAX_RELEASE_BYTES = 24 * 1024 * 1024;
const maxIndexBytes = 1024 * 1024;
const maxMcpBytes = 6 * 1024 * 1024;
const encoder = new TextEncoder();
const decoder = new TextDecoder("utf-8", { fatal: true });
const magic = "LLMWIKI1";
const prefixLength = magic.length + 4;

function validPath(path) {
  return typeof path === "string" && path.startsWith("/") && !/[\\\x00-\x1f\x7f]/.test(path) &&
    path.slice(1).split("/").every((part, i) => part && (!part.startsWith(".") || (i === 0 && part === ".well-known")));
}

const mediaTypes = {
  html: "text/html; charset=utf-8", md: "text/markdown; charset=utf-8", mdx: "text/markdown; charset=utf-8",
  txt: "text/plain; charset=utf-8", css: "text/css; charset=utf-8", js: "text/javascript; charset=utf-8",
  mjs: "text/javascript; charset=utf-8", json: "application/json", xml: "application/xml", map: "application/json",
  png: "image/png", svg: "image/svg+xml", jpeg: "image/jpeg", jpg: "image/jpeg", webp: "image/webp",
  ico: "image/x-icon", gif: "image/gif", avif: "image/avif", woff: "font/woff", woff2: "font/woff2",
};

function mediaType(path) {
  if (path === "/.well-known/api-catalog") return "application/linkset+json";
  const ext = path.slice(path.lastIndexOf(".") + 1).toLowerCase();
  return Object.hasOwn(mediaTypes, ext) ? mediaTypes[ext] : "application/octet-stream";
}

export function encodeRelease(mcpData, files) {
  const mcp = encoder.encode(JSON.stringify(mcpData));
  const index = encoder.encode(JSON.stringify({ mcpLength: mcp.length, files: files.map(([path, bytes]) => [path, bytes.byteLength]) }));
  const size = prefixLength + index.length + mcp.length + files.reduce((sum, [, bytes]) => sum + bytes.byteLength, 0);
  if (size > MAX_RELEASE_BYTES || index.length > maxIndexBytes || mcp.length > maxMcpBytes) {
    throw new Error("Release exceeds the Worker limits (24 MiB total, 1 MiB index, 6 MiB MCP JSON)");
  }
  const result = new Uint8Array(size);
  result.set(encoder.encode(magic));
  new DataView(result.buffer).setUint32(magic.length, index.length);
  result.set(index, prefixLength);
  let offset = prefixLength + index.length;
  result.set(mcp, offset);
  offset += mcp.length;
  for (const [, bytes] of files) {
    result.set(bytes, offset);
    offset += bytes.byteLength;
  }
  return result;
}

export function decodeRelease(buffer) {
  const bytes = buffer instanceof Uint8Array ? buffer : new Uint8Array(buffer);
  if (bytes.length < prefixLength || bytes.length > MAX_RELEASE_BYTES || decoder.decode(bytes.subarray(0, magic.length)) !== magic) {
    throw new Error("Unrecognized or oversized Wiki release");
  }
  const indexLength = new DataView(bytes.buffer, bytes.byteOffset, prefixLength).getUint32(magic.length);
  if (indexLength > maxIndexBytes || prefixLength + indexLength > bytes.length) throw new Error("Invalid release index length");
  let offset = prefixLength + indexLength;
  const { mcpLength, files } = JSON.parse(decoder.decode(bytes.subarray(prefixLength, offset)));
  if (!Array.isArray(files) || !Number.isSafeInteger(mcpLength) || mcpLength < 1 ||
      mcpLength > maxMcpBytes || offset + mcpLength > bytes.length) throw new Error("Invalid MCP section");
  const mcpData = JSON.parse(decoder.decode(bytes.subarray(offset, offset + mcpLength)));
  if (typeof mcpData?.site !== "string" || typeof mcpData?.pages?.["/"] !== "string" ||
      !Array.isArray(mcpData.routes) || !Array.isArray(mcpData.documents) || !mcpData.navigation) {
    throw new Error("Missing Blume MCP snapshot");
  }
  offset += mcpLength;
  const entries = new Map();
  for (const [path, length] of files) {
    if (!validPath(path) || entries.has(path) || !Number.isSafeInteger(length) || length < 0 || length > bytes.length - offset) {
      throw new Error("Invalid file entry in Wiki release");
    }
    entries.set(path, bytes.subarray(offset, offset + length));
    offset += length;
  }
  if (offset !== bytes.length || !entries.has("/index.html") || !entries.has("/llms.txt")) throw new Error("Incomplete Wiki release");
  return {
    mcpData,
    assets: {
      fetch(request) {
        if (request.method !== "GET" && request.method !== "HEAD") return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
        let path;
        try {
          path = decodeURIComponent(new URL(request.url).pathname);
        } catch {
          return new Response(null, { status: 400 });
        }
        const content = entries.get(path);
        if (!content) return new Response(null, { status: 404 });
        return new Response(request.method === "HEAD" ? null : content, {
          headers: { "Content-Type": mediaType(path), "Content-Length": String(content.byteLength), "Cache-Control": "no-cache" },
        });
      },
    },
  };
}
