import { readCappedBody, readCappedText } from "blume/core/request-body.ts";
import { createMcpFetchHandler } from "blume/ai/mcp/server.ts";
import { t as initialMcpData } from "virtual:blume-mcp-data";
import { serverInfo } from "virtual:blume-server-info";
import { makeReleaseReader, publishRelease, releaseJson, releaseStatus } from "./release_store.mjs";
import { decodeRelease, MAX_RELEASE_BYTES } from "./release_pack.mjs";
import { verifyReleaseToken } from "./release_auth.mjs";

const modern = "2026-07-28";
const legacy = "2025-11-25";
const initialHandler = createMcpFetchHandler(initialMcpData);
const activeRelease = makeReleaseReader(createMcpFetchHandler);
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
  "Access-Control-Allow-Headers": "Content-Type, Accept, MCP-Protocol-Version, MCP-Method, MCP-Name, MCP-Session-Id",
};

function rpcError(status, id, code, message, data) {
  return Response.json({ jsonrpc: "2.0", id, error: { code, message, data } }, { status, headers: cors });
}

async function mcp(request, invokeBlume) {
  if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
  if (request.method !== "POST") return invokeBlume(request);
  const body = await readCappedText(request, 65_536);
  if (body === undefined) return rpcError(413, null, -32600, "MCP request exceeds 64 KiB");
  let message;
  try {
    message = JSON.parse(body);
  } catch {
    return rpcError(400, null, -32700, "Invalid JSON");
  }
  const version = message?.params?._meta?.["io.modelcontextprotocol/protocolVersion"];
  const headers = new Headers(request.headers);
  const httpVersion = headers.get("MCP-Protocol-Version");
  const method = headers.get("MCP-Method");
  const name = headers.get("MCP-Name");
  const id = message?.id ?? null;
  if ((version && httpVersion && version !== httpVersion) || (method && method !== message?.method) ||
      (name && message?.method === "tools/call" && name !== message?.params?.name)) {
    return rpcError(400, id, -32600, "MCP request headers disagree with the JSON-RPC message");
  }
  if (message?.method === "server/discover" && message.jsonrpc === "2.0" && id !== null) {
    return Response.json({ jsonrpc: "2.0", id, result: {
      resultType: "complete", supportedVersions: [modern, legacy],
      capabilities: { tools: {}, resources: {} },
      _meta: { "io.modelcontextprotocol/serverInfo": serverInfo },
    } }, { headers: cors });
  }
  // Sites uses per-request discovery. Blume 2.2.7's SDK speaks the preceding
  // revision, but its stateless tool and resource operations have the same inputs.
  const modernRequest = (version || httpVersion) === modern;
  if (modernRequest) headers.set("MCP-Protocol-Version", legacy);
  if (modernRequest || !headers.get("Accept")?.includes("text/event-stream")) {
    headers.set("Accept", "application/json, text/event-stream");
  }
  const response = await invokeBlume(new Request(request.url, { method: "POST", headers, body }));
  if (!modernRequest || !response.headers.get("Content-Type")?.includes("application/json")) return response;
  const reply = await response.json();
  if (reply.result) reply.result.resultType = "complete";
  return Response.json(reply, { status: response.status, headers: cors });
}

async function releaseEndpoint(request, bucket) {
  if (!bucket) return releaseJson({ error: "Wiki storage is unavailable." }, 503);
  if (request.method === "GET") return releaseJson(await releaseStatus(bucket));
  if (request.method !== "PUT") return new Response(null, { status: 405, headers: { Allow: "GET, PUT" } });
  let version;
  try {
    version = await verifyReleaseToken(request);
  } catch {
    return releaseJson({ error: "A valid publishing workflow identity is required." }, 403);
  }
  const bytes = await readCappedBody(request, MAX_RELEASE_BYTES);
  if (!bytes) return releaseJson({ error: "Wiki release is too large." }, 413);
  try {
    const { mcpData } = decodeRelease(bytes);
    if (mcpData.site !== new URL(request.url).origin) throw new Error("Origin differs");
  } catch {
    return releaseJson({ error: "Invalid Wiki release for this Site." }, 400);
  }
  return publishRelease(bucket, version, bytes);
}

async function asset(request, assets) {
  if (!["GET", "HEAD"].includes(request.method)) return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
  const url = new URL(request.url);
  const path = url.pathname;
  const catalog = path === "/.well-known/api-catalog";
  const document = !catalog && (path.endsWith("/") || !path.split("/").pop().includes("."));
  if (document) {
    const route = path.replace(/\/$/, "");
    const preferred = request.headers.get("Accept")?.split(",")[0].split(";")[0].trim();
    url.pathname = preferred === "text/markdown" ? (route || "/index") + ".md" : route + "/index.html";
  }
  const response = await assets.fetch(new Request(url, request));
  const headers = new Headers(response.headers);
  if (response.ok) {
    if (catalog) headers.set("Content-Type", "application/linkset+json");
    if (/\.mdx?$/.test(url.pathname)) headers.set("Content-Type", "text/markdown; charset=utf-8");
    if (path.startsWith("/.well-known/")) headers.set("Access-Control-Allow-Origin", "*");
  }
  if (document) headers.append("Vary", "Accept");
  return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
}

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname;
    if (path === "/api/wiki-release") return releaseEndpoint(request, env.BUCKET);
    const release = await activeRelease(env.BUCKET);
    const response = path === "/mcp" || path === "/mcp/"
      ? await mcp(request, release?.invoke ?? initialHandler)
      : await asset(request, release?.assets ?? env.ASSETS);
    if (!release) return response;
    const headers = new Headers(response.headers);
    headers.set("X-Wiki-Revision", release.sha);
    headers.set("Cache-Control", "no-cache");
    return new Response(response.body, { status: response.status, statusText: response.statusText, headers });
  },
};
