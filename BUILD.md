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

## Blume MCP

MCP対応版は同じ記事を検証し、Blume 2.2.7のNodeアダプターでサイトと読み取り専用のMCPサーバーを一緒に生成する。リポジトリのルートで次を実行する。

~~~powershell
npm run build:mcp
npm run preview:mcp
~~~

同じPCのMCPクライアントには、接続方式に `Streamable HTTP`、URLに `http://127.0.0.1:4322/mcp` を指定する。ブラウザーで `http://127.0.0.1:4322/` を開き、記事の「Connect to MCP」から使っているクライアントの登録方法を選ぶこともできる。接続情報は `/.well-known/mcp.json` と `/.well-known/mcp/server-card.json` で取得できる。

記事は `search_docs` で検索し、検索結果の `route` を `get_page` に渡して本文を読む。`list_pages` は記事一覧、`get_navigation` は目次を返す。各記事をMarkdownのMCPリソースとして取得することもできる。[Blume公式のMCP仕様](https://useblume.dev/docs/discoverability/mcp)

サーバーを起動したまま別のターミナルで `npm run verify:mcp` を実行すると、ツール一覧と収録記事を照合し、各記事の本文がビルド済みMarkdownと一致するか確認する。記事を更新したらサーバーをCtrl+Cで止め、ビルドして起動し直す。

MCP対応版の出力先は `.generated/mcp/`。静的ホストに配信する `dist/` は従来の `npm run build` で生成する。ポートを変更する場合はビルド・起動・検証の各コマンドに同じ `-- --port 4323` などを渡す。

## 公開版のOAuth認証

公開版の MCP は Sites 上で動く。ローカル版を停止した状態で利用できる。

### ChatGPT・Codex から接続する

1. この Wiki を Sites に公開したアカウントで ChatGPT または Codex を開く。
2. プラグイン一覧の **Personal → Created by you → LLM Wiki** を開く。`Install` が表示されたらインストールし、`Connect` が表示されたら選択する。認証画面が開いたら、利用するアカウントと要求された権限を確認して接続を許可する。
3. 接続済みなら、チャットで「LLM Wiki を使って AllocFlow を検索し、該当記事の本文を取得して」と依頼する。`search_docs` で見つけた記事を `get_page` で読めれば接続は完了。インストール後にツールが表示されない場合は、新しいチャットで試す。

2026-12-03、ローカル版の停止を確認した後、この手順の接続確認で AllocFlow の記事を取得できた。[確認に使った記事](https://llmwiki-public-blume.workspace-705220.chatgpt.site/research/trading/ai-crypto-trader-20261120/allocflow.md)

### 外部のMCPクライアントから接続する

OAuth 対応のクライアントで **Streamable HTTP** を選び、サーバー URL に `https://llmwiki-public-blume.workspace-705220.chatgpt.site/mcp` を入力する。ブラウザーでログインするための設定値は次のとおり。2026-12-03に公開先で確認した。[保護リソースのメタデータ](https://llmwiki-public-blume.workspace-705220.chatgpt.site/.well-known/oauth-protected-resource/mcp)・[認可サーバーのメタデータ](https://auth.openai.com/.well-known/openid-configuration)

| 設定項目 | 値 |
| --- | --- |
| リソース識別子（`resource`） | `https://llmwiki-public-blume.workspace-705220.chatgpt.site/mcp` |
| 認可方式 | Authorization Code ＋ PKCE（`S256`） |
| 認可 URL | `https://auth.openai.com/api/accounts/authorize` |
| トークン URL | `https://auth.openai.com/api/accounts/oauth/token` |
| MCP が要求するスコープ | `openid resource.invoke email` |

1. クライアント ID の入力を求められたら、そのクライアント用に認可サーバーで登録された ID と、登録時のリダイレクト URI を使う。確認時点の認可サーバーの公開メタデータに動的登録用の `registration_endpoint` は掲載されていない。利用できる登録情報がない場合、この Wiki で接続を確認済みの方法は上記の「LLM Wiki」プラグイン。
2. クライアントで接続を開始する。ブラウザーで OpenAI にログインし、同意画面の権限を確認してクライアントに戻る。クライアントは認可要求とコード交換時に上記の `resource` を指定し、取得したアクセストークンを MCP リクエストの `Authorization: Bearer` ヘッダーで送る。[MCP の OAuth 仕様](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)
3. `list_pages` を呼び出して記事一覧が返ることを確認する。接続前の HTTP 401 はログインを求める応答。ログイン後も 401 が続く場合は、設定の `resource` が末尾の `/mcp` まで一致し、要求スコープが許可されているか確認する。

外部クライアントについて確認したのは公開メタデータと未認証時の応答まで。登録済みの外部クライアントを使った新規ログインは未検証。

## Sites での配信

`main` に push すると [Publish Wiki](https://github.com/caprice1026-disc/LLMwiki_public/actions/workflows/publish-wiki.yml) がそのコミットをチェックアウトし、記事の UUID、公開状態、リンクを検証する。Blume は `.wikiignore` を適用した記事から HTML・Markdown・目次・検索索引・MCP データを再生成する。削除した記事も次の版の目次や検索結果から消える。

ビルドが成功すると、公開ジョブが GitHub OIDC で Sites の Worker に認証し、検証済みの配信ファイル一式を R2 で切り替える。Web と MCP は同じ版を読む。ビルドやアップロードが失敗した場合は直前の版を配信する。公開先の [配信状態](https://llmwiki-public-blume.workspace-705220.chatgpt.site/api/wiki-release) の `sha` と Actions のコミットが一致すれば反映完了。失敗時は Actions のログを確認し、対象が現在の `main` であれば失敗ジョブを再実行できる。古いコミットの再実行で公開中の記事が巻き戻ることはない。

記事の更新にはローカルのサーバーや定期タスクは不要。配信パックは全体で24 MiB、うち MCP データは6 MiB、ファイル一覧は1 MiBまで。形式・容量を変える場合や Worker の処理・ストレージ設定を変更する場合は、Sites 自体も次の手順で再デプロイする。

Sites 用のビルドには本番の URL を使う。リポジトリのルートで実行する。

~~~powershell
npm run build:sites
~~~

`.generated/sites-origin-build` に Blume の生成物、`.generated/sites-dist` に Sites 用の Worker ができる。Sites のソースにはこのリポジトリの対象コミットを使い、後者を Sites 作業用チェックアウトの `dist/` に置いてパッケージ化する。公開先は `.openai/hosting.json` のプロジェクトで管理する。Web の記事・画像・目次も MCP と同じ R2 から配信するため、Sites のデプロイには `dist/client` を含めない。空の R2 に初めてデプロイした場合は、`main` で Publish Wiki を実行すると配信が始まる。

配信後は次のコマンドで、一般の閲覧者と同じ条件で記事を読めるか確認する。

~~~powershell
$wikiBuild = (Resolve-Path .generated/sites-origin-build).Path
node scripts/verify_sites.mjs --site https://llmwiki-public-blume.workspace-705220.chatgpt.site --input $wikiBuild --only web
~~~

Web の検証はトップページ、`/llms.txt`、個別記事の Markdown を取得する。`--only mcp` は匿名の MCP 接続を試し、認証が必要なら HTTP ステータスを表示する。接続できるサーバーでは、4つのツールと全記事の本文を検証する。

### 2026-12-03の公開版での確認

Sites の `/mcp` は OAuth 認証を要求し、匿名のクライアントには HTTP 401 を返した。ChatGPT／Codex では Sites が作成した「LLM Wiki」プラグインを使う。このプラグインから `list_pages` で60件を取得し、`get_navigation` で目次を読めた。`search_docs` で AllocFlow を見つけ、`get_page` で本文の評価条件まで確認した。

通常の HTTPS では全60記事の Markdown と `/llms-full.txt` をログインなしで取得できた。配信されたバイトは公開用ビルドと全件一致した。同日の ChatGPT の Web 取得ツールでは URL を直接開けず、ツールから理由の詳細は返らなかった。[記事一覧](https://llmwiki-public-blume.workspace-705220.chatgpt.site/llms.txt)・[確認に使った記事](https://llmwiki-public-blume.workspace-705220.chatgpt.site/research/trading/ai-crypto-trader-20261120/allocflow.md)

## LLM向けの取得先

通常のHTTP GETで、ログインやJavaScript実行を使わず取得できる。

ローカル配信でもMarkdownのContent-Typeをtext/markdown、文字コードをUTF-8に設定する。previewは生成された`_headers`の限定的な構文を読み、入口のLink、APIカタログの`application/linkset+json`とCORSも反映する。未対応の構文・ヘッダーは起動時に拒否する。Pages全体のルーティングを再現する機能ではない。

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

サイドバーも同じ表示記事集合から生成する。各フォルダーのindexを、その日本語タイトルを持つフォルダーの入口として一度だけ表示する。indexだけのフォルダーは単独ページとして残し、indexのないフォルダーでは子記事を案内する。生成設定は配信distには含めない。

Blume 2.2.7の生成HTMLには、検索入力のARIA、href未設定のチャット用リンク、SVGのhidden属性に仕様違反がある。`scripts/public_html.py`で該当するBlume要素だけをビルド時に補正する。検索入力をtext型のcomboboxにし、モバイル用のsearchヒントを付ける。チャット用リンクはそのページのMarkdown URLと既存の文面から生成し、SVGの非表示はCSSで指定する。元記事・スクリプト本文・node_modulesは変更しない。verifyは補正漏れも検出する。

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

常設のCloudflare Pages接続・資格情報の追加は未実施。2026-11-14にはQuick Tunnelを使って、生成物だけを一時的に外部配信した。これはPC上のサーバーを中継する検証であり、独立したホスティングや本番運用の実証ではない。

## Quick Tunnelでの外部検証

最初にTunnelを作成し、発行されたURLをbuildの`--site`へ渡す。既定のローカルURLのままでは、canonical・sitemap・LLM向け取得先に127.0.0.1が残る。通常のdistを保つ場合は、`--output .generated/tunnel-check/dist`で検証用の出力を分ける。

~~~powershell
cloudflared tunnel --url http://127.0.0.1:4322
npm run build -- --site https://ASSIGNED.trycloudflare.com --output .generated/tunnel-check/dist
npm run preview -- --port 4322 --output .generated/tunnel-check/dist
~~~

ASSIGNEDは実際に発行されたホスト名に置き換える。配信対象は生成distだけとし、リポジトリルートや非公開側を指定しない。検証後はTunnelとpreviewの両プロセスを終了する。

### AI取得の制限（2026-11-14確認）

通常のHTTPSでHTML・Markdown・llms.txt・llms-full.txt・JSONを取得できた一方、Quick Tunnelの外部robots.txtにはCloudflare管理の拒否規則が追加された。ChatGPT-User・OAI-SearchBot等への`Disallow: /`があり、ChatGPTのWeb取得ツールでは取得できなかった。ツールは詳細な失敗理由を返していないため、robotsだけが原因とは断定しない。

cloudflared 2026.11.0のhelpと[同版の公式実装](https://github.com/cloudflare/cloudflared/blob/2026.11.0/cmd/cloudflared/tunnel/quick_tunnel.go)に、Quick Tunnel利用者がこの設定を解除する手段は見つからなかった。ローカルrobots.txtの`Allow: /`を変更して解消済みとは扱わない。

外部LLMからの読み取りを検証する正式な公開先では、管理できるドメインのCloudflare設定で[管理robots](https://developers.cloudflare.com/bots/additional-configurations/managed-robots-txt/)と[Botポリシー](https://developers.cloudflare.com/bots/additional-configurations/block-ai-bots/)を確認し、必要なAgent／Searchを許可する。Trainingの許可は別判断。アカウント・ドメイン・資格情報の追加はこの検証では行っていない。

### 修正後の検証結果（2026-11-14）

Publicの実コンテンツは入口1件のみ。入口以外は、一時リポジトリに作った日本語の合成6ページで検証した。階層記事、indexだけのフォルダー、indexのないフォルダー、正常な160×80 PNGを含む。非公開記事の転送や、実記事としてのテストデータ登録は行っていない。

- 単体テスト58件成功。通常はスキップする実ビルド1件も、siteテスト7件の一部として実行して成功した。
- 通常Publicのbuild・verify成功。削除・非表示後の再ビルド、メニュー内の各記事URLの一意性も検証した。
- 最終6ページのHTML・Markdown・JSON・検索データ・画像・CSS/JS・内部ファイル非公開を含む外部HTTP検証87件が成功。200応答は生成物とのバイト一致を確認した。robots.txtの制限は前節の未解消事項として別扱い。
- Chromeで階層移動、日本語アンカー、日本語検索、画像のデコード、単独入口・索引なし記事への移動を確認した。フォルダー入口のメニュー重複も解消した。
- HTML補正後の4ページと404ページはW3C外部サービスで指摘0件。メニュー修正後のオンライン再検証はHTTP 429になったため中断し、最終6ページと404の取得済みHTML、および通常Publicの生成HTMLを、[公式Nu HTML Checker](https://github.com/validator/validator/releases/tag/latest) 26.11.9で検査した。`--Werror --skip-non-html`でエラー・警告とも0件。取得済みHTMLは外部応答とのバイト一致を確認している。
- 検証終了後に停止スクリプトを実行し、Tunnel・Pythonサーバーの終了と専用ポートの閉鎖を確認した。一時公開URLでサイト本文は取得できなくなった。

HTML検査はローカル版でも再実行できる。公式配布物のハッシュを確認し、展開した検証ツールを用いる。これは任意の追加検査で、ビルドや単体テストの必須依存にはしていない。

~~~powershell
vnu-runtime-image/bin/vnu.bat --format json --stdout --Werror --skip-non-html dist
~~~

## 公式資料

- [Blume](https://github.com/haydenbleasel/blume)
- [設定](https://useblume.dev/docs/configuration)、[コンテンツとルート](https://useblume.dev/docs/content)
- [日本語](https://useblume.dev/docs/content/i18n)、[検索](https://useblume.dev/docs/configuration/search)

2026-11-12確認。2.2.7の同梱ドキュメント・ソース・CLIと実ビルドも照合した。
