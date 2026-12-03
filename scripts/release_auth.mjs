import { createRemoteJWKSet, jwtVerify } from "jose";

const issuer = "https://token.actions.githubusercontent.com";
const audience = "https://llmwiki-public-blume.workspace-705220.chatgpt.site/api/wiki-release";
const keys = createRemoteJWKSet(new URL(issuer + "/.well-known/jwks"));
const owner = "caprice1026-disc";
const ownerId = "108645246";
const repoName = "LLMwiki_public";
const repoId = "1452676282";
const repo = owner + "/" + repoName;
const ref = "refs/heads/main";
const workflow = repo + "/.github/workflows/publish-wiki.yml@" + ref;
// GitHub issued name-only subjects before rolling out immutable-ID subjects.
// In either form the separate signed owner and repository IDs must also match.
const subjects = new Set([
  `repo:${repo}:ref:${ref}`,
  `repo:${owner}@${ownerId}/${repoName}@${repoId}:ref:${ref}`,
]);

function positiveIntegerString(value) {
  return typeof value === "string" && /^[1-9][0-9]*$/.test(value);
}

export async function verifyReleaseToken(request) {
  const header = request.headers.get("Authorization") || "";
  const match = /^Bearer ([^\s,]+)$/i.exec(header);
  if (!match) throw new Error("A GitHub Actions release token is required");

  let payload;
  try {
    ({ payload } = await jwtVerify(match[1], keys, {
      algorithms: ["RS256"],
      issuer,
      audience,
      requiredClaims: ["exp"],
    }));
  } catch {
    throw new Error("GitHub Actions token verification failed");
  }

  if (!subjects.has(payload.sub) ||
      payload.repository !== repo || payload.repository_id !== repoId ||
      payload.repository_owner !== owner || payload.repository_owner_id !== ownerId ||
      payload.ref !== ref || payload.workflow_ref !== workflow ||
      !["push", "workflow_dispatch"].includes(payload.event_name)) {
    throw new Error("Token is not from the main release workflow");
  }
  if (typeof payload.sha !== "string" || !/^[0-9a-f]{40}$/.test(payload.sha) ||
      (payload.workflow_sha !== undefined && payload.workflow_sha !== payload.sha) ||
      ![payload.run_id, payload.run_number, payload.run_attempt].every(positiveIntegerString)) {
    throw new Error("Token contains invalid release identifiers");
  }
  return { sha: payload.sha, runId: payload.run_id, runNumber: payload.run_number, runAttempt: payload.run_attempt };
}
