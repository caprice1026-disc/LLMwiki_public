# LLMwiki_public

Wiki全記事の正本。新規記事と更新はこのリポジトリの `docs/` に集約する。一般公開可能な内容を扱い、GitHubリポジトリ自体はPrivateを維持する。

Blume 2.2.7で生成するWikiの公開先は [LLM Wiki](https://llmwiki-public-blume.workspace-705220.chatgpt.site/)。LLM向けに [Markdownの目次](https://llmwiki-public-blume.workspace-705220.chatgpt.site/llms.txt) とMCPの検索・本文取得ツールを用意している。[Sites 配信と検証の手順](BUILD.md#sites-での配信)

## 使い始める

- [共通エージェントルール](AGENTS.md)
- [Wiki編集ルール（記事の置き場所・メモの書式・過去の指摘）](.agent.md)
- [記事・リンク・添付の契約](CONTENT.md)
- [公開承認の手順](PUBLICATION.md)
- [検証コマンドと制限](VALIDATION.md)
- [ビルド・ローカル閲覧・LLM向け取得](BUILD.md)
- [MCPサーバーの起動と接続](BUILD.md#blume-mcp)
- [公開版のOAuth認証](BUILD.md#公開版のoauth認証)
- [記事テンプレート](templates/article.md.template)
- [Wikiの入口](docs/index.md)
- [次工程](TODO.md)

~~~text
docs/                   公開可能な承認済み記事
assets/                 記事から参照する画像
templates/              実情報を含まないテンプレート
scripts/                ローカル検証
tests/                  合成データのテスト
~~~

~~~powershell
python scripts/wiki.py check
python -m unittest discover -s tests -v
~~~

記事追加は人間の承認とファイル単位の照合を経て行う。テンプレートはdraftから始め、完成前の実記事をここへ保存しない。approvedは記事の登録状態であり、実サイトへのデプロイ状況とは別に扱う。

Publicの閲覧画面はBlumeで静的HTMLを生成し、他のLLMがJavaScript実行やログインなしで読める構成にする。公式Blumeは静的HTML・検索索引・Markdown・llms.txt / llms-full.txtの生成に対応する（[公式README](https://github.com/haydenbleasel/blume)、2026-11-12確認）。承認済み記事を.wikiignoreで絞ったexport-siteの出力だけをビルド入力にする。

`main` に push すると、GitHub Actions が記事を検証して Blume を再ビルドし、公開中の Web・検索・MCP を同じ版に更新する。公開されたコミットは[配信状態](https://llmwiki-public-blume.workspace-705220.chatgpt.site/api/wiki-release)の `sha` で確認できる。[ビルドと再実行の手順](BUILD.md#sites-での配信)

## プロジェクトごとの整理

`docs/projects/` にプロジェクトのフォルダを作る。入口はindex.mdにし、記事への相対リンクをまとめる。記事が増えたらテーマごとのサブフォルダに分ける。

~~~text
docs/projects/example/
  index.md              プロジェクトの入口
  overview.md           概要
  topic/
    findings.md         テーマごとの記事
~~~

プロジェクト名・テーマ名はフォルダ名と見出しで示す。

1. 既存記事を検索し、追加先のプロジェクトを選ぶ。
2. 新規記事だけUUIDを生成し、[テンプレート](templates/article.md.template)へ本文と出典を記入する。
3. プロジェクトのindexにリンクを追加し、checkを実行する。

記事のidは内部識別用のUUIDで、改名・移動・公開昇格でも維持する。記事の表示名はtitleで管理する。移動前にはbacklinksで被参照箇所を調べ、移動後に相対リンクを直す。

## 根拠の確認と公開候補の管理

記事更新日と資料確認日を分ける。任意の出典台帳については[記事契約](CONTENT.md)を参照。

~~~powershell
python scripts/wiki.py sources
python scripts/wiki.py sources --article-id ARTICLE_UUID
python scripts/wiki.py backlinks --path ARTICLE_PATH
~~~

ARTICLE_UUIDは記事のid、ARTICLE_PATHはリポジトリ内の実在ファイルの相対パスへ置き換える。

公開候補は元の保管場所で整え、元記事のsource_pathと公開先のdestination_pathを指定する。public/approvedの確認を経て、公開先の配置に合わせて相対リンクを変換する。既公開の参照先は同じUUIDの宛先版を依存先として固定し、再転送しない。承認手順は[公開手順](PUBLICATION.md)を参照する。

## 記事の統合（2026-11-20）

2026-11-20にトップを含む52記事を両リポジトリに登録した。2026-12-03にさらに8記事を追加し、共通記事3件を更新した。集約時点の全60記事を[インデックス](docs/index.md)からたどれる。
