# Public Wikiのビルドとローカル閲覧

## 起動

必要環境はNode.js 22.23.4以上、npm 10以上、Python 3.10以上、Git。Blumeは公式npmの2.2.7（MIT）に固定し、依存全体をpackage-lock.jsonへ記録する。Nodeの下限はAstro依存の要件も含む。確認環境はNode 24.22.1、npm 11.21.2、Python 3.10.9。

リポジトリのルートで実行する。

~~~powershell
npm ci
npm run build
npm run preview
~~~

閲覧先は http://127.0.0.1:4321/ 。distだけを配信し、127.0.0.1にバインドする。終了はCtrl+C。記事変更後はbuildとブラウザ再読み込みを行う。Pythonの実行ファイルはWIKI_PYTHONで変更できる。

## LLM向けの取得先

通常のHTTP GETで、ログインやJavaScript実行を使わず取得できる。

ローカル配信でもMarkdownのContent-Typeをtext/markdown、文字コードをUTF-8に設定する。

| パス | 内容 |
| --- | --- |
| /llms.txt | 記事一覧と取得先 |
| /llms-full.txt | 全記事本文 |
| /index.md | トップのMarkdown |
| /テーマ/記事.md | 個別記事のMarkdown |
| /api/docs/pages.json | 記事一覧JSON |
| /api/docs/pages/index.json | トップの本文を含むJSON |
| /openapi.json | JSON APIの仕様 |
| /sitemap.xml | HTMLページ一覧 |

~~~powershell
python -X utf8 -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:4321/llms-full.txt').read().decode('utf-8'))"
~~~

localhostはこのPCへ到達できるクライアント用。クラウド上のLLMがPCへ接続できることは意味しない。公開ホストへ配信後は、そのURLを使う。

## ビルドの境界

Publicリポジトリ全体を既存validatorで検証し、export-siteと同じ処理で.wikiignoreを適用する。privateやdraftの記事は非表示でもエラーになる。フィルター済みexportのdocsだけをBlumeの入力とし、表示記事が参照する画像だけを配信用に用意する。非表示先へのリンクはエラーにする。

相対リンクを公開ルートへ変換し、ファイル名に対応するslugを固定する。先頭H1はBlumeのタイトルへ統合する。元Markdownは変更しない。新規作業ディレクトリでビルドし、HTML・検索データ・Markdown・llmsを同じ記事集合から生成する。出力検証に成功してからdistを置き換えるため、削除・非表示記事の古い出力を残さない。

直接のblume buildは設定で拒否し、ラッパー経由の実行を要求する。配信するのはdistだけで、.generated、node_modules、運用資料、Git履歴は配信しない。.wikiignoreは[公開承認](PUBLICATION.md)の代わりではない。Private記事の自動転送機能はない。

## 検証

~~~powershell
python -X utf8 -B scripts/wiki.py check
npm test
npm run test:site
npm run build
npm run verify
~~~

npm testは単体テスト。実ビルドを伴う1件はtest:siteで実行する。

test:siteは一時Public Gitリポジトリの日本語階層記事・画像・非表示記事を使い、実Blume出力をHTTP取得する。HTML本文、Markdown、llms、JSON、検索データ、画像、非表示本文と運用資料の非混入、再ビルド後の削除反映を確認する。実記事や通常のdistは変更しない。

verifyは直前の通常ビルドについて、ページごとのHTML・Markdown・llms-full・画像と見出しを確認する。HTTP検証はtest:siteと起動中サーバーへのGETで行う。

今回の実確認では、npm ci後のビルドに加え、ブラウザでの日本語検索と、Blumeが公開するWebMCPのget_page・search_docsを呼び出して本文を取得した。外部LLM APIへの送信や課金は行っていない。

## 公開ホストへの引き渡し

~~~powershell
npm run build -- --site https://wiki.example.com
~~~

example.comを実際の本番URLに置き換える。WIKI_SITE_URLでも指定可能。ドメイン直下への配置を前提とし、サブパス配置は未対応。

設計上の公開先はCloudflare Pages。Publicリポジトリだけを接続し、ビルドコマンドをnpm run build、配信ディレクトリをdist、本番ブランチをmainとする。必要なNode・npm・Pythonを用意し、WIKI_SITE_URLを本番URLへ設定する。他ブランチのプレビューは無効化する。接続時には[公式ビルド設定](https://developers.cloudflare.com/pages/configuration/build-configuration/)と[ブランチ設定](https://developers.cloudflare.com/pages/configuration/branch-build-controls/)を確認する。

今回の範囲はローカル生成・配信・取得検証まで。Cloudflare接続、一般公開、資格情報の追加は未実施。

## 公式資料

- [Blume](https://github.com/haydenbleasel/blume)
- [設定](https://useblume.dev/docs/configuration)、[コンテンツとルート](https://useblume.dev/docs/content)
- [日本語](https://useblume.dev/docs/content/i18n)、[検索](https://useblume.dev/docs/configuration/search)

2026-11-12確認。2.2.7の同梱ドキュメント・ソース・CLIと実ビルドも照合した。
