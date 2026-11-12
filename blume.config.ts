import { defineConfig } from "blume";

// The wrapper supplies only the validated, filtered export as this project's docs.
if (process.env.WIKI_PREPARED !== "1") {
  throw new Error("Run npm run build; direct Blume builds bypass .wikiignore validation.");
}

export default defineConfig({
  title: "LLM Wiki",
  description: "公開された記事を、テーマごとに辿れるWikiです。",
  content: { root: "export/docs" },
  theme: { accent: "blue", mode: "light" },
  navigation: { sidebar: { display: "group" } },
  i18n: { defaultLocale: "ja", locales: [{ code: "ja", label: "日本語" }] },
  deployment: { site: process.env.WIKI_SITE_URL },
  seo: { og: { enabled: false } },
  agents: { llmsTxt: true, api: true, skillMd: false, catalog: false, mcp: { enabled: false } },
});
