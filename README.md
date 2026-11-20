# LLMwiki_public

一般公開可能な記事だけを保管するWikiソース。GitHubリポジトリ自体はPrivateを維持する。GitHub Markdownが正本。

Blume 2.2.7で静的Wikiを生成し、ローカルで閲覧できる。個人的な知識・会話・原設計資料・公開申請記録・非公開Git履歴は含めない。Quick Tunnelによる一時的な外部取得を検証済み。常設ホストへのデプロイは未実施で、検証範囲と制限は[ビルド手順](BUILD.md)に記録する。

## 使い始める

- [共通エージェントルール](AGENTS.md)
- [記事・リンク・添付の契約](CONTENT.md)
- [公開承認の手順](PUBLICATION.md)
- [検証コマンドと制限](VALIDATION.md)
- [ビルド・ローカル閲覧・LLM向け取得](BUILD.md)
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

検証とexport-siteを経由するbuildコマンドでBlumeを実行する。HTML、検索データ、Markdown、llms.txt、llms-full.txt、JSON APIを同じ表示記事から生成する。ActionsやCloudflareの接続は別工程。[実行手順](BUILD.md)を参照。

## プロジェクトごとの整理

Privateではprojects配下、Publicではdocs/projects配下にプロジェクトのフォルダを作る。入口はindex.mdにし、記事への相対リンクをまとめる。記事が増えたらテーマごとのサブフォルダに分ける。

~~~text
projects/example/
  index.md              プロジェクトの入口
  overview.md           概要
  topic/
    findings.md         テーマごとの記事
~~~

PublicではPrivateのパスの先頭にdocs/を付ける（例: projects/example/index.md → docs/projects/example/index.md）。プロジェクト名・テーマ名はフォルダ名と見出しで示す。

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

ユーザーの全記事登録の指示により、PrivateとPublicの既存記事を統合した。トップを含む52記事を、Privateと同じUUID・本文・階層で保管する。プロジェクト、リサーチ、気になることの入口は[インデックス](docs/index.md)から案内する。以後もPublicの記事を追加・更新したらPrivateへ反映する。将来のPrivate記事の自動公開は行わない。
