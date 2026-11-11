# ローカル検証

必要環境: Python 3.10以上、Git。依存パッケージのインストールは不要。

リポジトリのルートで次を実行する。

~~~powershell
python scripts/wiki.py check
python scripts/wiki.py check --base-ref origin/main
python -m unittest discover -s tests -v
git diff --check
~~~

`wiki.py check` は追跡済みファイルとGit ignore対象外の新規ファイルを読む。追跡済みであればignore指定されたファイルも対象。実ファイルの内容を検証し、失敗時は終了コード1、成功時は0を返す。未追跡のignore対象を公開素材に使わない。

確認するもの:

- Frontmatterの必須キー、型、値、日付、重複ID
- 任意の出典台帳のschema、記事UUID参照、URL・版・確認日・再現状態、重複
- 改名履歴の連鎖・追記性・schema v3からの巻戻し拒否
- プロジェクト－テーマ－文書の3段番号、記事UUIDへの一意な予約、所有者の一致、廃止状態、counter・履歴の整合性
- 旧v1/v2からの移行記録、旧台帳との完全一致、全記事の旧番号・新番号とUUID維持、移行履歴の改変拒否
- origin/main（または--base-ref）に対する分類ノードの衝突・削除・再利用の検出。事前fetchは手動で必要
- 相対リンク、存在、単純な見出しアンカー、境界越え
- 添付の場所・種類・画像シグネチャ、公開側の未参照画像
- 大文字小文字のパス衝突、symlink、不正なGit tree entry
- 公開用のファイルallowlist、public/approved条件
- Markdown・テンプレート・JSON内の代表的な秘密鍵/トークン形式

非公開側の `docs/reference/` は原資料の保全領域であり、Frontmatter・リンク・秘密情報パターン検証の対象外。公開ツリーへコピーしてよいという意味ではない。受領時に別途内容を点検する。

未対応: 完全なCommonMark/YAML、画像のデコード、EXIF除去、個人情報判定、外部URLの存在/認可、マルウェア検査、Blumeビルド、ホスティングされたSiteの描画・性能・認証検証、リモートCI。現行Markdown subsetの詳細は [記事契約](CONTENT.md) を参照。

テストは一時Gitリポジトリと合成データを使う。外部通信、実リポジトリのcommit・pushは行わない。テスト用PNGシグネチャは画像の安全性やデコード成功の証拠ではない。
