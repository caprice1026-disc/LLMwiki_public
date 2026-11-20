---
id: 1585d937-fc0d-4624-8446-f8ab973849bf
title: "MIRIX-2.0：記録を保持し、出典付きの関係索引を整理する"
category: ai-trpg-research
tags: ["ai-trpg", "memory", "provenance", "graph"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# MIRIX-2.0：記録を保持し、出典付きの関係索引を整理する

## 論文で確認したこと

MIRIX-2.0は六種の記憶を扱い、出来事と知識の記録を参照する関係索引を作ります。保存層もLLMが作った記憶であり、「入力原文を無加工で完全保存する保証」とは異なります。semantic AutoDreamは索引を統合しますが、procedural AutoDreamはスキルを編集・削除できます。[本文v1 §2.2、§2.5、Appendix A.1](https://arxiv.org/html/2611.12068v1)

LongMemEval-Sの300問では、M0が58.8%、索引を加えたM1が70.0%、索引とAutoDreamを使うM2が72.6%。14.3ポイント差はM2とHyperMemの58.3%の比較です。ユーザー記憶評価は各1ランです。[Table 7、§3](https://arxiv.org/html/2611.12068v1)

文書3課題の取込時間はM1がM0の3.8〜4.0倍。AutoDreamを無効にした条件の経過時間で、API料金やM2全体の費用ではありません。構成要素をまとめて追加する比較なので、出典参照だけの効果は分離できません。[Table 12、§3.5、§5](https://arxiv.org/html/2611.12068v1)

## 公式実装を読む際の確認事項

確認commitは `9077e4b229dd8f61c5703b431a97788c6b61acfb`。[公式README](https://github.com/Mirix-AI/MIRIX/blob/9077e4b229dd8f61c5703b431a97788c6b61acfb/README.md)と[評価設定](https://github.com/Mirix-AI/MIRIX/blob/9077e4b229dd8f61c5703b431a97788c6b61acfb/evals/GRAPH_MEMORY.md)を確認しました。

READMEのResultsにはLongMemEval-Sの72.6%を「graph alone」と説明する箇所があります。一方、論文Table 7と評価設定ではM2はgraph＋AutoDreamです。本記事の成績は論文の構成に合わせ、再現時にはこの説明差を確認事項として残します。

README上のgraph memoryは既定で無効です。有効時のAutoDreamもgraph-onlyが既定ですが、設定で変更できます。「全モードで保存本文を絶対に変更しない」とは一般化しません。今回は設定資料の読解までで、インストール・実行はしていません。

## AI_TRPG_への応用案

以下は独自提案です。EngineとApplicationが確定したEventを正本として保持し、検索用の人物・場所・時刻・関係索引を再生成可能にします。MIRIXの抽出済み記憶を、そのままゲームの確定記録と同一視する案ではありません。[現行設計との対応](architecture-and-scope.md)

「誰が、いつ、誰に、何を渡したか」を一組にし、元Event・状態versionへ戻れるようにします。同名人物の誤結合、別時刻の授受の混同、受け取り前後の所有者の逆転を、[原記録へ戻る評価](evidence-retrieval-evaluation.md)の事例へ加える案です。

索引を統合しても、元Eventを上書きしたり、同名だからといって人物IDを統合したりしません。情報を取得する際には、Campaign、対象役割、当時と現在の公開範囲を確認します。秘密の存在や関係が索引名だけから漏れる場合も、本文の漏洩と合わせて評価します。

## 出典と確認範囲

- 原題：MIRIX-2.0: Multi-Agent Memory System
- 著者：Wei-Chieh Huang、Weizhi Zhang、Jiayan Nan、Peng Xia、Yu Wang
- [書誌・初回版](https://arxiv.org/abs/2611.12068v1)：2026-11-09 08:43:21 UTC提出
- 確認日：2026-11-13。v1本文、公式README、評価設定を読解。論文成績の追試、索引統合の精度、TRPGでの検索性能と権限制御は未検証

[関連研究へ戻る](index.md)
