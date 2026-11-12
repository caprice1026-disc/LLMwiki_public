# ローカル検証

必要環境: Python 3.10以上、Git。依存パッケージのインストールは不要。

リポジトリのルートで次を実行する。

~~~powershell
python scripts/wiki.py check
python -m unittest discover -s tests -v
git diff --check
~~~

`wiki.py check` は追跡済みファイルとGit ignore対象外の新規ファイルを読む。追跡済みであればignore指定されたファイルも対象。実ファイルの内容を検証し、失敗時は終了コード1、成功時は0を返す。未追跡のignore対象を公開素材に使わない。

確認するもの:

- Frontmatterの必須キー、型、値、日付、重複ID
- 任意の出典台帳のschema、記事UUID参照、URL・版・確認日・再現状態、重複
- 相対リンク、存在、単純な見出しアンカー、境界越え
- 添付の場所・種類・画像シグネチャ、公開側の未参照画像
- 大文字小文字のパス衝突、symlink、不正なGit tree entry
- 公開用のファイルallowlist、public/approved条件
- Markdown・テンプレート・JSON内の代表的な秘密鍵/トークン形式

非公開側の `docs/reference/` は原資料の保全領域であり、Frontmatter・リンク・秘密情報パターン検証の対象外。公開ツリーへコピーしてよいという意味ではない。受領時に別途内容を点検する。

未対応: 完全なCommonMark/YAML、画像のデコード、EXIF除去、個人情報判定、外部URLの存在/認可、マルウェア検査、ホスティングされたSiteの描画・性能・認証検証、リモートCI。現行Markdown subsetの詳細は [記事契約](CONTENT.md) を参照。

テストは一時Gitリポジトリと合成データを使う。外部通信、実リポジトリのcommit・pushは行わない。テスト用PNGシグネチャは画像の安全性やデコード成功の証拠ではない。

## Blumeのローカル検証

静的ビルド・HTTP取得・非表示反映は、[ビルド手順](BUILD.md)のtest:site、build、verifyで確認する。通常の単体テストでスキップされる実ビルド1件は、test:siteで明示的に実行する。外部のLLM APIへの送信や本番ホストへのデプロイは行わない。
