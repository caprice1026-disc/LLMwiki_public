import { defineConfig } from "blume";
import { node } from "blume/deploy";
import { readFileSync } from "node:fs";

// The wrapper supplies only the validated, filtered export as this project's docs.
if (process.env.WIKI_PREPARED !== "1") {
  throw new Error("Run npm run build; direct Blume builds bypass .wikiignore validation.");
}
const sidebar = JSON.parse(readFileSync(new URL("./sidebar.json", import.meta.url), "utf8"));
const mcp = process.env.WIKI_BUILD_MCP === "1";
const site = process.env.WIKI_SITE_URL;

export default defineConfig({
  title: "LLM Wiki",
  description: "公開された記事を、テーマごとに辿れるWikiです。",
  content: { root: "export/docs" },
  theme: { accent: "blue", mode: "light" },
  navigation: { sidebar: { display: "group", items: sidebar } },
  i18n: { defaultLocale: "ja", locales: [{ code: "ja", label: "日本語" }] },
  deployment: mcp ? node({ site }) : { site },
  seo: { og: { enabled: false } },
  agents: { llmsTxt: true, api: true, skillMd: false, catalog: false, mcp: { enabled: mcp, route: "/mcp" } },
});
