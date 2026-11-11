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
