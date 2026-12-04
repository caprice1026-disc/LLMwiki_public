---
id: 8e9d1220-8b85-4760-93a8-5f011192c551
title: "AI暗号資産トレーダーの関連研究：監査・採用審査・リスク制御"
category: bot-research
tags: ["crypto", "llm", "reinforcement-learning", "research", "index"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-12-04
evidence: mixed
---

# AI暗号資産トレーダーの関連研究

2026年10月23〜30日号、10月30日〜11月6日号の主要6論文を整理した。資料確認日は2026-11-13。**取り入れる価値があるのは、注文の監査、戦略変更の採用審査、学習器の外側のリスク制限である。5分足Perpでの収益優位性は確認できていない。**

| 論文 | 役立つ対象 | 先に読む限界 |
| --- | --- | --- |
| [FIDES-Live](fides-live.md) | 注文・約定・台帳・報告の照合 | 現物の模擬約定で、原ログからの再構築は未実施 |
| [Reward Alignment](reward-alignment.md) | 指定したリスク選好と学習方策の整合 | 保存方策の再計算は収益改善の証明ではない |
| [Trading Agent Swarms](trading-agent-swarms.md) | 複数LLMの建玉集中と同時決済の監視 | 条件ごとの独立反復が不足、推論費用も利益から未控除 |
| [Hard to Fool](hard-to-fool.md) | レビュー提案を未使用データで落とす採用審査 | 全キャンペーン未再現、公開版は参考実装 |
| [Dynamic Multi-Pair Trading](dynamic-multi-pair-rl.md) | seed別評価と外側のリスク制御 | 最良seed依存、Funding・実際の清算は未モデル化 |
| [Beyond Anonymous Order Flow](wallet-order-flow.md) | 発注前の逆選択リスク判断 | 秒単位の予測改善で、5分売買の利益は未確認 |

[6研究の比較とBinance検証](comparison.md)では、何を実際に計算したか、何が不合格だったか、残る不具合を一覧にした。原論文の著者報告と独自実験を混同しない。

## 確認範囲と出典

後続の[2026-12-04号の一次確認](../../../research/trading/ai-crypto-trader-20261204/index.md)では、QuantCortex・匿名化データ上のLLM評価・Active Weightsを整理した。既存の清算見逃しを踏まえ、共通会計の検査から始める3方式比較と障害復旧を提案している。この追補では学習・バックテストを実行していない。

既存6件の研究の正本はbot_researchの固定commit `6db1f50d2314b522d16dc4e5b46bf065643ff93c`。[前週の検証記録](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_validation_20261031/REPORT.md)と[11月13日の追補](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_review_20261113/RESEARCH_SUMMARY.md)にコード・CSV・ハッシュ・一次資料リンクを保存した。今回のWiki整備で市場リプレイを再実行したわけではない。追補の清算不具合を旧報告より優先して読む。

2026-11-13の初回取込では、調査結果をPrivate Wikiへ整理し、remote mainへ反映した。2026-11-20のユーザー指示により、記事をPublic Wikiにも登録した。戦略の本番採用や実注文は、この資料の整理・公開とは別の判断として残る。

[bot_researchの研究案内](../index.md)
