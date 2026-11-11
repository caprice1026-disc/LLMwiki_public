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

## 文書番号と採番

現在の入口記事は「LLMwiki（1）→案内（1-1）→Wiki（1-1-1）」。記事UUIDを保ったまま、この番号を入口記事専用にした。

記事の `id` は不変のUUID。人が読む `classification` は **プロジェクト番号－プロジェクト内のテーマ番号－テーマ内の文書連番** を表す。たとえば `1-2-3` は「プロジェクト1、テーマ2の3番目の文書」。同じテーマに文書を追加すると末尾が増え、別テーマの末尾は1から始まる。完全な番号を複数記事で共有しない。

[classification-registry.json](classification-registry.json) のschema v3を正本とする。rootへの登録でプロジェクト、その下でテーマ、テーマの下で文書を採番する。文書ノードのarticle_idにはその記事のUUIDを予約し、記事のidとの一致を検証する。categoryは従来連携用slugで、採番の根拠にはしない。

1. `new-id` で新しい記事のUUIDを1個生成する。既存記事の更新・改名・ファイル移動では生成し直さない。
2. `classify-list` のnodesからプロジェクトとテーマを選ぶ。必要な親がない場合だけ新規登録する。
3. テーマをparentにして、同じUUIDを `--article-id` に渡し、文書番号を予約する。
4. [記事テンプレート](templates/article.md.template)のidにそのUUID、classificationに返された文書番号を入れる。記事と台帳を一緒に検証・commitする。

~~~powershell
git fetch origin
python scripts/wiki.py new-id
python scripts/wiki.py classify-list
python scripts/wiki.py classify-add --parent root --name "新しいプロジェクト" --expect CURRENT_SHA256
python scripts/wiki.py classify-add --parent PROJECT_CODE --name "新しいテーマ" --expect NEW_SHA256
python scripts/wiki.py classify-add --parent THEME_CODE --name "文書の名称" --article-id ARTICLE_UUID --expect NEWEST_SHA256
python scripts/wiki.py check --base-ref origin/main
~~~

大文字部分はプレースホルダー。1コマンドずつ実行し、expectには直前のlistまたは採番結果のsha256、parentには選んだ親のcodeを入れる。既存のテーマへ文書を追加する場合は最後のclassify-addだけを実行する。新規記事ごとに予約が必要で、既存文書の番号を流用しない。

記事ファイルより先に番号を予約できる。予約だけの文書ノードも有効だが、一度mainへ登録した番号は未使用・廃止でも再利用しない。同じ記事UUIDに別番号を重ねて予約することも拒否する。文書名は説明用ラベルであり、番号の所有者はarticle_idで判断する。

`classify-list` は数値で並べるので1-2-2は1-2-10より先になる。台帳ノード固有のidと記事UUIDであるarticle_idを混同しない。プロジェクト・テーマ名は同じ親の有効ノード内で重複不可。文書のラベルが同じでも記事UUIDと番号が別なら登録できる。

名称の変更は履歴付きで行う。番号・記事UUID・親子関係は変わらない。記事titleを変更する場合は別途本文側も編集する。

~~~powershell
python scripts/wiki.py classify-rename --code 1-2 --name "テーマの新名称" --reason "範囲を明確にする" --date 2026-11-12 --expect CURRENT_SHA256
python scripts/wiki.py classify-retire --code 1-2-3 --expect CURRENT_SHA256
~~~

文書番号を廃止する前に、記事を削除するかprivateの記事をarchivedにする。未使用の予約も廃止できる。廃止したノード・counter・記事UUIDとの対応は残す。有効な子がある親は先に廃止できない。テーマ変更を伴う再採番は通常の改名に含めず、別途対応表を伴う移行として設計する。

## 同時編集と競合時の手順

同じcheckoutでは排他lockと台帳SHA-256の一致を確認してから原子的に更新する。古いSHAや別プロセスのlockがあれば書かない。lockが残った場合は、記録されたPIDと作業状況を確認し、処理が停止していると確認できた場合だけ片付ける。

別checkoutの番号は共有mainに通常pushで受理されるまで仮番号。checkはorigin/mainの台帳とノードUUID・記事UUID・履歴を比較し、衝突・削除・番号の使い回しを検出する。ネットワークfetchは行わないので、commit/push前にfetchする。

pushの非fast-forwardや採番衝突が出た場合:

1. 現在のbranchと記事差分を保持する。force pushや台帳全体のours/theirs採用をしない。
2. 最新mainのプロジェクト・テーマと、衝突した番号のarticle_idを確認する。
3. 最新mainを基にした作業branchで既存のプロジェクト・テーマを選び、未反映の文書だけ採番し直す。すでに同じ記事UUIDが登録済みならその番号を使う。
4. 自分の記事のclassificationを合わせる。記事UUIDは維持し、別記事の番号は流用しない。
5. 台帳と記事を一緒に検証・commitする。公開計画の番号対応やhashが変わる場合は再生成・再承認する。

サーバー側の予約サービス・必須CI・branch保護は未導入。通常pushとローカル検証を組み合わせた運用となる。

## 旧番号からの移行と公開転送

2026-11-12に旧「大分類－中分類－共有小分類」から現行の文書番号へ移行した。schema v1/v2は過去記録の読み取り用に残し、現行のcheckと公開計画にはschema v3を必要とする。旧版のCLIで現在の台帳を更新しない。

台帳のmigrationには旧台帳全体と記事UUIDごとの旧番号・新番号、理由、日付を保持する。旧baseからの移行では全記事の対応とUUIDの維持を検証する。移行後は履歴と割当を変更・削除できない。単なる分類名の上書きによる番号の使い回しは認めない。

private/publicの台帳は独立した番号空間。公開先に公開可能なプロジェクト・テーマを登録し、**公開する記事と同じUUIDに文書番号を予約する**。既公開記事の更新にはそのUUIDに割り当て済みの番号を使う。target_classificationはその公開側の文書番号を指定する。別記事の番号を使った計画は拒否する。非公開台帳・分類名・counter・移行記録は転送しない。

公開計画schema v4は記事UUIDを保ち、classificationと相対リンクを宛先に合わせたoutput_textおよびSHA-256を固定する。記事は承認済みoutput_textをUTF-8化したバイト、画像は元commitの固定バイトを使う。選択にはsource_path・destination_path・target_classificationが必須。旧計画の承認は流用せず、新しい台帳とcommitを基に再生成する。

実装対象はMarkdown契約・台帳・CLI・検証・公開計画。Sitesへの番号表示や並び替えは未実装で、Siteの公開・デプロイは別工程。

## 根拠の確認と公開候補の管理

記事更新日と根拠の確認日を分けて管理する。[記事契約](CONTENT.md)の任意の出典台帳を利用し、次のコマンドで一覧を確認する。

~~~powershell
python scripts/wiki.py sources
python scripts/wiki.py sources --article-id ARTICLE_UUID
python scripts/wiki.py backlinks --path docs/index.md
~~~

backlinksのpathは対象リポジトリ内の実在ファイルへ置き換える。Privateではprojects配下などを指定できる。

公開候補は元の保管場所のまま選択できる。public/approvedの確認と、明示したdocs配下の宛先へのリンク変換を経て計画を生成する。既公開の参照先は同じUUIDの宛先版を依存先として固定し、再転送しない。元側もpublic/approvedであることが必要。計画schema v4の承認・依存先確認は[公開手順](PUBLICATION.md)を参照する。
