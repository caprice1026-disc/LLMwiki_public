# LLMwiki_public

一般公開可能な記事だけを保管するWikiソース。GitHubリポジトリ自体はPrivateを維持する。GitHub Markdownが正本。

現在は汎用scaffoldとテンプレートのみ。個人的な知識・会話・原設計資料・公開申請記録・非公開Git履歴は含めない。サイトのビルド・デプロイは未実装。

## 使い始める

- [共通エージェントルール](AGENTS.md)
- [記事・リンク・添付の契約](CONTENT.md)
- [公開承認の手順](PUBLICATION.md)
- [検証コマンドと制限](VALIDATION.md)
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

記事追加は人間の承認とファイル単位の照合を経て行う。テンプレートはdraftから始め、完成前の実記事をここへ保存しない。入口ページのapprovedは汎用scaffoldの記述状態であり、実サイト公開や実記事の承認を示さない。

Blumeは公式パッケージ・バージョン・設定確認まで未導入。ActionsやCloudflareの接続も別工程。ローカル検証に成功しても、push・マージ・一般公開を自動実行しない。

## 分類番号と採番

記事の `id` は不変のUUID。人が読む分類は `classification: 1-2-12` のように大分類・中分類・小分類の3段階で表す。同じ小分類に複数の記事を置けるが、記事UUIDはそれぞれ異なる。`category` は従来連携用のslugとして残し、階層の正本は分類台帳とする。

[classification-registry.json](classification-registry.json) は各親の下で登録順に1から採番する台帳。rootへの登録が大分類、大分類の下が中分類、中分類の下が小分類になる。新しい記事を同じ小分類へ追加するだけなら採番せず、既存の3段階コードを使う。

~~~powershell
git fetch origin
python scripts/wiki.py classify-list
python scripts/wiki.py classify-add --parent root --name "技術" --expect CURRENT_SHA256
python scripts/wiki.py classify-add --parent MAJOR_CODE --name "LLM" --expect NEW_SHA256
python scripts/wiki.py classify-add --parent MIDDLE_CODE --name "エージェント" --expect NEWEST_SHA256
python scripts/wiki.py check --base-ref origin/main
~~~

大文字部分はプレースホルダー。1コマンドずつ実行し、`--expect` には直前のlistまたは採番結果の `sha256`、`--parent` には返されたcodeを入れる。既存の親を使うならlistで選ぶ。採番結果は新しいcode・revision・sha256を返す。

`classify-list` は数字単位で並べるため、`1-2-2` は `1-2-10` より先になる。表示順を文字列で比較しない。台帳の名前や番号を手で上書きせず、記事のUUIDと分類ノードのUUIDも混同しない。

分類を廃止する場合は、利用中の記事を別分類へ移すかprivate記事をarchivedにしてから実行する。子分類が残る親は先に廃止できない。

~~~powershell
python scripts/wiki.py classify-retire --code 1-2-12 --expect CURRENT_SHA256
~~~

廃止済みのノードとcounterは残し、番号を再利用しない。削除・採番巻き戻し・廃止の取消・履歴のない分類名変更は検証で拒否する。改名はUUID・番号を維持し、旧名・新名・理由・日付を履歴へ追記する。

~~~powershell
python scripts/wiki.py classify-rename --code 1-1-1 --name "新しい分類名" --reason "分類の意味を明確にする" --date 2026-11-12 --expect CURRENT_SHA256
~~~

初回改名時に分類台帳schema v1からv2へ移行する。v1の既存台帳は引き続き利用できる。実行前にlistのSHAを取得し、fetch後のbase比較も行う。

## 同時編集と競合時の手順

既存のdocs/index.mdはUUIDを維持し、汎用分類「案内 → Wiki → はじめに」の1-1-1を追加済み。次に新しい大分類を登録すると2になる。

同じcheckoutでは排他lockと台帳SHA-256の一致を確認してから原子的に更新する。古いSHAや別プロセスのlockがあれば書かない。lockが残った場合は、記録されたPIDと作業状況を確認し、処理が停止していると確認できた場合だけ片付ける。

別checkoutの採番結果は、共有mainに通常pushで受理されるまでは仮番号。同じ番号を別分類として採番すると、分類ノードの不変UUIDと改名履歴との照合で衝突を検出する。`check` はローカルのorigin/mainがあれば自動比較するが、ネットワークfetchは行わない。commit/push前に必ずfetchしてから検証する。先に共有mainへ登録された順が正式な採番順になる。

pushの非fast-forwardや分類の衝突が出た場合:

1. 現在のbranchと記事差分を保持し、force pushや台帳全体のours/theirs採用をしない。
2. fetch後の最新mainと、衝突したcode・分類ノードUUID・分類名を確認する。
3. 最新mainを基にした別の作業branchで、登録済みの同じ分類を再利用するか、未登録分類をコマンドで採番し直す。
4. 自分の変更記事のclassificationだけを新しい番号へ合わせる。記事UUIDは維持する。
5. 台帳と記事を一緒に検証・commitする。公開申請の分類対応やhashが変わる場合は計画を再生成し、再承認する。

これはGitの通常pushと検証を組み合わせた運用。サーバー側の予約サービス・必須CI・branch保護は導入しておらず、任意の手編集やforce操作まで防ぐ仕組みではない。

## 既存記事と公開転送

旧記事はUUID・本文を維持し、台帳へ分類を登録したうえで `classification` を追記する。未分類を推測して自動採番しない。分類番号が欠ける記事や、台帳にない番号は検証エラーになる。

private/publicの台帳は独立した番号空間で、同じ番号でも同じ意味とは限らない。公開先の分類名は公開してよいものだけを別途登録・レビューする。公開申請では各記事に `target_classification` を明示し、既存の公開側小分類へ対応付ける。privateの台帳全体・分類名・counter・分類ノードUUIDを転送しない。

公開計画schema v3は記事UUIDを維持し、Frontmatterのclassificationと配置に依存する相対リンクを変換した `output_text` とそのSHA-256を固定する。コピーする本文は元記事のバイトではなく、承認済み `output_text` をUTF-8化したもの。画像は従来通り元commitの固定バイトを照合する。選択JSONの旧文字列配列と宛先未指定のv2選択は受け付けない。各記事にsource_path・destination_path・target_classificationを指定する。

実装済みなのはMarkdown契約・台帳・CLI・検証・公開計画。Sitesの画面への番号表示や並び替えは未実装であり、今回の変更でサイトを公開・デプロイしない。

## 根拠の確認と公開候補の管理

記事更新日と根拠の確認日を分けて管理する。[記事契約](CONTENT.md)の任意の出典台帳を利用し、次のコマンドで一覧を確認する。

~~~powershell
python scripts/wiki.py sources
python scripts/wiki.py sources --article-id ARTICLE_UUID
python scripts/wiki.py backlinks --path docs/index.md
~~~

backlinksのpathは対象リポジトリ内の実在ファイルへ置き換える。Privateではprojects配下などを指定できる。

公開候補は元の保管場所のまま選択できる。public/approvedの確認と、明示したdocs配下の宛先へのリンク変換を経て計画を生成する。既公開の参照先は同じUUIDの宛先版を依存先として固定し、再転送しない。元側もpublic/approvedであることが必要。計画schema v3の承認・依存先確認は[公開手順](PUBLICATION.md)を参照する。
