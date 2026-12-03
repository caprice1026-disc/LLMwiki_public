import assert from "node:assert/strict";
import test from "node:test";
import { exportJWK, generateKeyPair, SignJWT } from "jose";
import { verifyReleaseToken } from "../scripts/release_auth.mjs";

const issuer = "https://token.actions.githubusercontent.com";
const audience = "https://llmwiki-public-blume.workspace-705220.chatgpt.site/api/wiki-release";
const repo = "caprice1026-disc/LLMwiki_public";
const ref = "refs/heads/main";
const sha = "0123456789abcdef0123456789abcdef01234567";
const subject = "repo:caprice1026-disc@108645246/LLMwiki_public@1452676282:ref:" + ref;

test("release authentication accepts only signed releases for the designated repository and workflow", async t => {
  const key = await generateKeyPair("RS256");
  const publicJwk = { ...await exportJWK(key.publicKey), kid: "test", alg: "RS256", use: "sig" };
  t.mock.method(globalThis, "fetch", async (url) => {
    assert.equal(String(url), issuer + "/.well-known/jwks");
    return Response.json({ keys: [publicJwk] });
  });
  const now = Math.floor(Date.now() / 1000);
  const base = {
    iss: issuer, aud: audience, sub: subject, exp: now + 300, iat: now, nbf: now - 5,
    repository: repo, repository_id: "1452676282", repository_owner: "caprice1026-disc",
    repository_owner_id: "108645246", ref, workflow_ref: repo + "/.github/workflows/publish-wiki.yml@" + ref,
    event_name: "push", sha, workflow_sha: sha, run_id: "125", run_number: "12", run_attempt: "2",
  };
  async function request(overrides = {}, signingKey = key.privateKey, algorithm = "RS256") {
    const token = await new SignJWT({ ...base, ...overrides })
      .setProtectedHeader({ alg: algorithm, kid: "test" }).sign(signingKey);
    return new Request(audience, { method: "POST", headers: { Authorization: "Bearer " + token } });
  }

  const result = { sha, runId: "125", runNumber: "12", runAttempt: "2" };
  assert.deepEqual(await verifyReleaseToken(await request()), result);
  assert.deepEqual(await verifyReleaseToken(await request({ event_name: "workflow_dispatch" })), result);
  assert.deepEqual(await verifyReleaseToken(await request({ sub: "repo:" + repo + ":ref:" + ref })), result);
  assert.deepEqual(await verifyReleaseToken(await request({ workflow_sha: undefined })), result);
  await assert.rejects(verifyReleaseToken(new Request(audience)));

  const otherKey = await generateKeyPair("RS256");
  await assert.rejects(verifyReleaseToken(await request({}, otherKey.privateKey)));
  const otherAlgorithm = await generateKeyPair("PS256");
  await assert.rejects(verifyReleaseToken(await request({}, otherAlgorithm.privateKey, "PS256")));
  for (const overrides of [
    { iss: "https://example.org" }, { aud: "https://example.org" },
    { exp: undefined }, { exp: now - 1 }, { nbf: now + 60 },
    { sub: "repo:" + repo + ":pull_request" }, { repository: "other/LLMwiki_public" },
    { repository_id: "1" }, { repository_owner: "other" }, { repository_owner_id: "2" },
    { ref: "refs/heads/feature" }, { workflow_ref: repo + "/.github/workflows/test.yml@" + ref },
    { event_name: "pull_request_target" }, { sha: "bad" }, { workflow_sha: "f".repeat(40) },
    { run_id: 125 }, { run_number: "0" }, { run_attempt: "-1" },
  ]) {
    await assert.rejects(verifyReleaseToken(await request(overrides)), undefined,
      "must reject an invalid " + Object.keys(overrides)[0]);
  }
});
