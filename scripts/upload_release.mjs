import { readFile } from "node:fs/promises";
import { decodeRelease } from "./release_pack.mjs";

const endpoint = "https://llmwiki-public-blume.workspace-705220.chatgpt.site/api/wiki-release";
const env = process.env;

async function request(url, options, step) {
  const response = await fetch(url, {
    ...options,
    redirect: "error",
    signal: AbortSignal.timeout(90_000),
  });
  if (!response.ok) throw new Error(`${step} failed (HTTP ${response.status})`);
  return response;
}

async function publish() {
  const [file] = process.argv.slice(2);
  if (!file || !env.GITHUB_SHA || !env.GITHUB_RUN_ID || !env.GITHUB_RUN_ATTEMPT ||
      !env.GITHUB_TOKEN || !env.ACTIONS_ID_TOKEN_REQUEST_URL || !env.ACTIONS_ID_TOKEN_REQUEST_TOKEN ||
      env.GITHUB_REF !== "refs/heads/main" || env.GITHUB_REPOSITORY !== "caprice1026-disc/LLMwiki_public") {
    throw new Error("Run this publisher in the Public Wiki main workflow with a release file");
  }

  // A slower build or a rerun may reach the serial publish job after a newer push.
  const ref = await request(`https://api.github.com/repos/${env.GITHUB_REPOSITORY}/git/ref/heads/main`, {
    headers: { Authorization: `Bearer ${env.GITHUB_TOKEN}`, Accept: "application/vnd.github+json" },
  }, "Reading main");
  const head = (await ref.json()).object?.sha;
  if (!head) throw new Error("GitHub returned no main commit");
  if (head !== env.GITHUB_SHA) {
    console.log(`Skipped superseded commit ${env.GITHUB_SHA}; main is ${head}.`);
    return;
  }

  const body = await readFile(file);
  const tokenUrl = new URL(env.ACTIONS_ID_TOKEN_REQUEST_URL);
  tokenUrl.searchParams.set("audience", endpoint);
  const tokenResponse = await request(tokenUrl, {
    headers: { Authorization: `Bearer ${env.ACTIONS_ID_TOKEN_REQUEST_TOKEN}` },
  }, "Requesting the release identity");
  const token = (await tokenResponse.json()).value;
  if (!token) throw new Error("GitHub returned no OIDC token");
  await request(endpoint, {
    method: "PUT",
    headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/octet-stream" },
    body,
  }, "Publishing the release");

  const status = await request(endpoint, { cache: "no-store" }, "Reading the published revision");
  const { sha, runId, runAttempt } = await status.json();
  if (sha !== env.GITHUB_SHA || runId !== env.GITHUB_RUN_ID || runAttempt !== env.GITHUB_RUN_ATTEMPT) {
    throw new Error("The live Wiki does not report this workflow run and commit");
  }
  const { mcpData } = decodeRelease(body);
  const paths = ["/index.md", "/llms.txt", ...mcpData.routes.map(page => page.route)];
  async function checkPage(path) {
    const url = new URL(path, endpoint);
    if (url.origin !== new URL(endpoint).origin) throw new Error("Unexpected Wiki route: " + path);
    const page = await request(url, { cache: "no-store" }, "Checking " + path);
    await page.arrayBuffer();
    if (page.headers.get("X-Wiki-Revision") !== sha) {
      throw new Error(path + " does not report the published commit");
    }
  }
  // Browsers fetch linked pages and assets concurrently. Exercise overlapping
  // requests here as well so request-scoped Worker failures surface in CI.
  for (let start = 0; start < paths.length; start += 4) {
    await Promise.all(paths.slice(start, start + 4).map(checkPage));
  }
  console.log(`Verified ${mcpData.routes.length} Wiki pages at ${sha} (run ${runId}, attempt ${runAttempt}).`);
}

publish().catch(error => {
  console.error(error.message);
  process.exitCode = 1;
});
