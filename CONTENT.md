# 記事・リンク・添付の契約

GitHub Markdownが正本。Python 3.10以上の標準ライブラリだけで検証する最小仕様であり、完全なYAML/Markdownパーサーではない。

## 記事の配置

privateの対象はルートの `index.md` と、`inbox/`、`memory/`、`projects/`、`research/`、`daily/`、`publish-candidates/` のMarkdown。publicの対象は `docs/` のMarkdown。すべての記事（indexも含む）にFrontmatterが必要。運用説明・テンプレート・原資料は記事として検索登録しない。

公開対象の記事・添付は、それぞれ `docs/` と `assets/` だけに置く。publicには初期の運用ファイルの明示allowlistもある。新しいプログラム・設定の追加にはallowlist変更のレビューが必要。

最上位のインデックスから、プロジェクト・リサーチなどの入口へ進み、その下にプロジェクトやテーマのフォルダを置く。トップでは大分類とその直下の項目までを案内し、個別記事は各フォルダのindex.mdから案内する。各index.mdはフォルダ自体の入口であり、メニュー上で別記事として重複させない。Privateのトップはindex.md、Publicのトップはdocs/index.md。記事の識別にはUUID、表示にはtitle、案内には相対リンクを使う。

### トレードの長期的な展望

`docs/research/trading/long-term-outlook/` の個別記事は、記録日（日本時間）を先頭に置き、Frontmatterの `title` と本文見出しを `YYYYMMDD_タイトル`、ファイル名を `YYYYMMDD_英数字slug.md` とする。`index.md` は対象外。元資料の公開日は本文で区別し、結果や見立ての変更は日付付きで追記する。元のタイトルの日付と仮説は上書きしない。詳しくは[長期的な展望の入口](docs/research/trading/long-term-outlook/index.md)を参照。

## Frontmatter

必須キーは `id, title, category, tags, status, visibility, created, updated, evidence`。不明・重複キーはエラー。

- `id`: 小文字UUID。`python scripts/wiki.py new-id` で生成。ファイル名から生成せず、移動しても維持。
- `title`: 非空文字列。`category`: 記事の種類を表す小文字英数字とハイフンのslug。配置はフォルダとindexで管理する。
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

## Wikiで表示しないファイル

ルートの.wikiignoreは表示専用の除外設定。Git管理、記事検証、公開承認の対象は変えない。Private・Publicとも、メニュー・検索・本文・静的サイトの入力から除外する。アクセス制御や秘密情報の保管手段ではない。

1行1パターン。空行と先頭が # の行は無視する。すべてリポジトリルート基準で、先頭の / は省略できる。末尾 / はフォルダ配下、* は / をまたがない文字列、** は階層をまたぐ文字列、? は / 以外の1文字。**/ は0階層にも一致する。大文字小文字は区別する。否定（!）、文字クラス、バックスラッシュのエスケープは未対応で、設定エラーにする。gitignoreの完全互換ではない。上限16 KB・256ルール・1行500文字。

~~~text
# 運用Markdown
/README.md
# 下書き
projects/**/draft-*.md
# 指定フォルダ全体
projects/example/internal/
~~~

Privateの初期設定はREADME.mdなどの運用Markdownとdocs等を除外する。トップのindex.mdは表示する。Publicではdocsが記事領域なので、docs全体を除外しない。ファイルに一致する規則を削除すると表示対象へ戻る。設定ファイルがなければ追加の除外なし。隠しファイル・隠しフォルダは常にサイト出力対象外。

~~~powershell
python scripts/wiki.py site-files
python scripts/wiki.py export-site --output .generated/site-preview
~~~

site-filesは表示用Markdown・添付の一覧を返す。export-siteは検証後、同じ一覧の内容だけを新規ディレクトリへ書き出す。以前の非表示ファイルが残らないよう、既存の出力ディレクトリは再利用しない。ビルドごとに新しい出力先を使う。元の記事や除外ファイルは削除しない。

PublicのBlumeビルドはこの出力のdocsと、表示記事が参照する添付だけを入力にする。除外ファイルをHTML・検索索引・Markdown・llms.txtへ含めず、表示記事に除外先へのリンクがあればビルドを失敗させる。Blume自体が.wikiignoreを読むわけではない。Private Sitesでは同じcommitの設定を本文取得前に適用し、除外した記事への相対リンクは閲覧画面で開けなくなる。
