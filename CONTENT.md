# 記事・リンク・添付の契約 v4

GitHub Markdownが正本。Python 3.10以上の標準ライブラリだけで検証する最小仕様であり、完全なYAML/Markdownパーサーではない。

## 記事の配置

privateの対象は `inbox/`、`memory/`、`projects/`、`research/`、`daily/`、`publish-candidates/` のMarkdown。publicの対象は `docs/` のMarkdown。これらのフォルダでは全記事（indexも含む）にFrontmatterが必要。運用説明・テンプレート・原資料は記事として検索登録しない。

公開対象の記事・添付は、それぞれ `docs/` と `assets/` だけに置く。publicには初期の運用ファイルの明示allowlistもある。新しいプログラム・設定の追加にはallowlist変更のレビューが必要。

## Frontmatter

必須キーは `id, title, category, classification, tags, status, visibility, created, updated, evidence`。不明・重複キーはエラー。

- `id`: 小文字UUID。`python scripts/wiki.py new-id` で生成。ファイル名から生成せず、移動しても維持。
- `title`: 非空文字列。`category`: 従来連携用の小文字英数字とハイフンのslug。分類番号の代わりにはならない。
- `classification`: 台帳に登録されたプロジェクト番号-テーマ番号-文書連番（例 `1-2-3`）。テーマ内の3番目の文書を表す。正整数3つ、0・先頭ゼロは禁止。完全な番号は記事ごとに一意で、台帳のarticle_idと記事のidが一致すること。
- `tags`: 重複のないslug配列。JSON形式の `["agent", "memory"]` または2スペースの `- tag` リスト。
- `status`: `draft / review / approved / archived`。
- `visibility`: `private / public`。publicは公開候補として整備されたことを示し、それだけでは公開を許可しない。
- `created / updated`: `YYYY-MM-DD`。実在日付かつcreated以前のupdatedは禁止。
- `evidence`: `confirmed / user-decision / hypothesis / unverified / mixed`。複数種類が混在する記事はmixedにし、本文で区分する。

スカラーはプレーンな文字列またはJSON形式のダブルクォート文字列。複数行値、アンカー、型タグ、ネスト、インラインコメントは未対応。例は [テンプレート](templates/article.md.template) を参照する。

public記事は `visibility: public` と `status: approved` が必須。実記事の承認には別途人間の証跡が必要。公開された実サイトの状態とstatusを混同しない。

## 出典台帳

任意の `source-registry.json` で、記事更新日とは独立に根拠の確認日・対象版・再現状態を持つ。台帳がない既存リポジトリも有効。schema_versionは1、articlesは配列で、各要素にarticle_idとsources配列を持つ。

sourcesの各要素は `url, ref, checked, reproduction` の4キー。urlは認証情報を含まないhttp/https URL、refは確認した版（Git資料では完全なcommit SHA）、checkedは実在するYYYY-MM-DD。reproductionは `not-run / reproduced / failed / unavailable`。順に、再実行していない、自ら再現した、再現に失敗した、必要資料が得られない、を表す。原資料に成功と書かれているだけではreproducedにしない。

記事UUIDの存在、台帳内の重複記事、同じ記事内の重複url/ref、各値と未知キーをcheckで検証する。複数出典や異なる版を記録できる。部分登録を認め、未登録と確認済みを混同しない。記事のupdatedを変えてもcheckedは変えない。

`python scripts/wiki.py sources` で未登録記事も含む一覧をJSON表示する。`--article-id UUID` で1件に絞り込める。外部資料の更新確認・ダウンロードは自動実行しない。

private/publicの台帳は独立。公開計画はprivateの出典台帳を転送しない。Publicで必要な出典は本文の承認済みリンクまたは独立にレビューした出典台帳として管理する。

## 採番台帳

classification-registry.jsonのschema v3では、1段目がプロジェクト、2段目がプロジェクト内のテーマ、3段目がテーマ内の文書。各ノードはcode・id・name・retiredを持ち、文書ノードだけarticle_idを追加する。article_idは文書を所有する記事UUID。記事のidと一致しなければエラーで、同じUUIDを複数の番号に予約することもできない。予約済みで記事ファイルがまだないノードは許可する。

各親のnextは1から始まり登録ごとに増える。完全な3段番号は記事ごとに一意。ノードのid・code・記事UUIDとの対応は不変で、廃止時はノードを残してretiredにする。廃止・欠番の再利用、counterの巻戻し、履歴の削除は禁止。分類名を変えても番号を変えない。プロジェクト・テーマ名は同一親の有効ノード内で重複不可。文書名の重複は認める。

classify-addでは文書登録時に --article-id が必須。classify-renameで旧名・新名・理由・日付をrename_historyへ追記する。台帳変更は期待SHA・排他lock・原子的置換・base比較を通し、改名履歴の連鎖・追記性と現在名を検証する。revisionは現行台帳の登録・廃止・改名の総数。詳細は[READMEの採番手順](README.md)を参照。

旧schema v1/v2は旧記録の読み取りに限って対応する。現行のcheckはv3を要求する。一度だけの移行ではmigrationにprevious_registry（旧台帳全体）、articles（article_id / old_code / new_code）、reason、dateを保存する。旧baseの台帳と完全一致し、base全記事のUUIDと旧番号、および作業ツリーの新番号が対応することを確認する。旧revisionは旧台帳内に保全し、新台帳のrevisionは新しい登録数から数える。以後migrationは不変。新規のv3台帳ではmigrationはnull。

private/publicの番号空間は独立。公開側には公開可能な名称だけを登録し、元記事と同じUUIDへ予約した文書番号を公開計画のtarget_classificationに指定する。非公開の台帳と移行記録はコピーしない。廃止済み番号を使えるのはarchived記事だけ。publicはapproved必須なので、有効な番号を必要とする。

## 相対リンク

移動・改名前は `python scripts/wiki.py backlinks --path projects/example.md` で被参照箇所をJSON表示できる。public側ではdocs配下のパスを指定する。通常の運用Markdownも調べ、コード内のリンク文字列と非公開のdocs/reference原資料は除く。このコマンド自体は移動・書換えをしない。

`[表示名](../category/article.md)` のインライン形式を用いる。ファイル名は小文字ASCIIのslugを推奨し、拡張子を含める。パスは大文字小文字も一致させる。日本語の本文と見出しは利用可能。

見出しリンクはATX形式（`# 見出し`）の単純な見出しに限る。見出しを小文字化し、句読点等を削除、空白をハイフンにする。重複には `-1` 以降を付ける。複雑な装飾付き見出しや完全なGitHub互換は未対応。

絶対ファイルパス、リポジトリ外への `../`、バックスラッシュ、ローカルURLのquery、二重URLエンコードは拒否。外部の通常リンクはhttp/https/mailtoのみ。外部URLの到達性やアクセス権は自動確認しない。

HTML、wikilink、参照形式リンク、画像の外部URL、空白や括弧を含むリンク先は未対応で検証エラーになる。必要ならファイル名をslugにする。コードフェンスとインラインコード内はリンクとして扱わない。表・リスト等の表示品質はレンダラー導入時に別途検証する。

## 添付

画像・添付は `assets/` に置き、記事から相対参照する。例: `![図](../assets/topic/diagram.png)`。1ファイル5 MiB以下を当面のローカル上限とする。

画像はPNG/JPEG/WebP。privateのみPDF/TXTも許可。SVG、HTML、実行ファイルは対象外。publicの画像は参照が必要で、未参照ファイルを拒否する。現行検証は先頭バイトと拡張子の照合のみ。破損画像、EXIF、位置情報、顔、権利関係、画像内の秘密情報の安全性は保証しない。

公開前に画像を開いて内容を確認し、必要な再エンコード・メタデータ除去を行い、その最終バイトで申請し直す。自動除去は未実装。R2、大容量ファイル、全文・ベクトル検索indexは将来対応で、生成indexはGit管理しない。
