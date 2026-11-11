# 記事・リンク・添付の契約 v2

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

## 分類台帳

`classification-registry.json` にcode、分類ノード固有のid、name、retiredを保持する。各親のnext counterは1から始まり、登録ごとに増える。廃止時はノードを消さずretiredにする。revisionは登録と廃止の回数を保持する。ノードのid・番号・名前は不変で、削除・再利用は不可。

台帳変更はCLIの排他lock・期待SHA・原子的置換を通す。origin/mainとの履歴比較で、同一codeを異なるノードとして採番した衝突や履歴の欠落を検出する。数値タプルでソートし、通常pushで共有mainに受理された登録順を正式な順とする。複数checkout間の予約サーバーはないため、ローカル番号は反映前には仮番号。[READMEの採番・競合手順](README.md)に従う。

private/publicの台帳は独立。公開側には公開可能な分類名だけを登録する。公開計画でtarget_classificationを明示し、記事UUIDを維持しながら出力の分類番号を変換する。privateの台帳や名前はコピーしない。廃止済み分類を使えるのはprivateのarchived記事だけで、公開対象は有効な小分類を必要とする。

## 相対リンク

`[表示名](../category/article.md)` のインライン形式を用いる。ファイル名は小文字ASCIIのslugを推奨し、拡張子を含める。パスは大文字小文字も一致させる。日本語の本文と見出しは利用可能。

見出しリンクはATX形式（`# 見出し`）の単純な見出しに限る。見出しを小文字化し、句読点等を削除、空白をハイフンにする。重複には `-1` 以降を付ける。複雑な装飾付き見出しや完全なGitHub互換は未対応。

絶対ファイルパス、リポジトリ外への `../`、バックスラッシュ、ローカルURLのquery、二重URLエンコードは拒否。外部の通常リンクはhttp/https/mailtoのみ。外部URLの到達性やアクセス権は自動確認しない。

HTML、wikilink、参照形式リンク、画像の外部URL、空白や括弧を含むリンク先は未対応で検証エラーになる。必要ならファイル名をslugにする。コードフェンスとインラインコード内はリンクとして扱わない。表・リスト等の表示品質はレンダラー導入時に別途検証する。

## 添付

画像・添付は `assets/` に置き、記事から相対参照する。例: `![図](../assets/topic/diagram.png)`。1ファイル5 MiB以下を当面のローカル上限とする。

画像はPNG/JPEG/WebP。privateのみPDF/TXTも許可。SVG、HTML、実行ファイルは対象外。publicの画像は参照が必要で、未参照ファイルを拒否する。現行検証は先頭バイトと拡張子の照合のみ。破損画像、EXIF、位置情報、顔、権利関係、画像内の秘密情報の安全性は保証しない。

公開前に画像を開いて内容を確認し、必要な再エンコード・メタデータ除去を行い、その最終バイトで申請し直す。自動除去は未実装。R2、大容量ファイル、全文・ベクトル検索indexは将来対応で、生成indexはGit管理しない。
