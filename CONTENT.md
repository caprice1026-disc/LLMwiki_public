# 記事・リンク・添付の契約 v3

GitHub Markdownが正本。Python 3.10以上の標準ライブラリだけで検証する最小仕様であり、完全なYAML/Markdownパーサーではない。

## 記事の配置

privateの対象は `inbox/`、`memory/`、`projects/`、`research/`、`daily/`、`publish-candidates/` のMarkdown。publicの対象は `docs/` のMarkdown。これらのフォルダでは全記事（indexも含む）にFrontmatterが必要。運用説明・テンプレート・原資料は記事として検索登録しない。

公開対象の記事・添付は、それぞれ `docs/` と `assets/` だけに置く。publicには初期の運用ファイルの明示allowlistもある。新しいプログラム・設定の追加にはallowlist変更のレビューが必要。

## Frontmatter

必須キーは `id, title, category, classification, tags, status, visibility, created, updated, evidence`。不明・重複キーはエラー。

- `id`: 小文字UUID。`python scripts/wiki.py new-id` で生成。ファイル名から生成せず、移動しても維持。
- `title`: 非空文字列。`category`: 従来連携用の小文字英数字とハイフンのslug。分類番号の代わりにはならない。
- `classification`: 台帳に登録された大分類-中分類-小分類（例 `1-2-12`）。正整数3つ、0・先頭ゼロは禁止。同じ分類を複数記事で共有できる。記事UUIDの一意性は別に検証する。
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

## 分類台帳

`classification-registry.json` にcode、分類ノード固有のid、name、retiredを保持する。各親のnext counterは1から始まり、登録ごとに増える。廃止時はノードを消さずretiredにする。ノードのid・番号は不変で、削除・再利用は不可。

旧schema v1はそのまま読める。初回の `classify-rename` でv2へ移行し、rename_historyにcode / old_name / new_name / reason / dateを追記する。revisionは登録・廃止・改名の総数。期待SHA・排他lock・base比較の下で改名し、旧履歴の改変や削除、履歴なしの名前変更、v1への巻戻し、廃止分類の改名、同じ親の現役分類名との衝突を拒否する。改名だけでは記事のUUID・分類番号を変えない。

台帳変更はCLIの排他lock・期待SHA・原子的置換を通す。origin/mainとの履歴比較で、同一codeを異なるノードとして採番した衝突や履歴の欠落を検出する。数値タプルでソートし、通常pushで共有mainに受理された登録順を正式な順とする。複数checkout間の予約サーバーはないため、ローカル番号は反映前には仮番号。[READMEの採番・競合手順](README.md)に従う。

private/publicの台帳は独立。公開側には公開可能な分類名だけを登録する。公開計画でtarget_classificationを明示し、記事UUIDを維持しながら出力の分類番号を変換する。privateの台帳や名前はコピーしない。廃止済み分類を使えるのはprivateのarchived記事だけで、公開対象は有効な小分類を必要とする。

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
