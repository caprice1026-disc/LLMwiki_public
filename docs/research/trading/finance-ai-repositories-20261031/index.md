---
id: 55822b04-c22f-4e7e-a6ac-68e4f5cbf1ae
title: "金融・AI GitHub 10選：用途と検証上の注意"
category: research
tags: ["trading", "ai", "github"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# 金融・AI GitHub 10選：用途と検証上の注意

## この調査の位置づけ

2026年10月31日の [wincy.eth（@gusik4ever）の投稿](https://x.com/gusik4ever/status/2116504471907791240) が紹介した10リポジトリを、用途別に読み直した記録。配置先はユーザー指定の「リサーチ → トレード」。確認日は2026年11月13日。

X本体は取得できず、本文は [FxTwitterの取得結果](https://api.fxtwitter.com/gusik4ever/status/2116504471907791240) を経由して確認した。投稿内リンク先の公式READMEを別途照合し、以下の詳細記事では確認したcommitを固定して参照する。投稿画像の検証、紹介論文の精読、コード監査、バックテストの再現は実施していない。

## 先に押さえる点

この一覧は利益率ランキングではない。投稿の週次スター増分は集計期間・取得方法を独立確認できておらず、注目度の参考にとどまる。異なる市場・用途の道具を、単一の「儲かるAI」として比較しない。

| 投稿内順位 | リポジトリ | 投稿が示した週間増分 | 主な役割 |
| --- | --- | --- | --- |
| 1 | TradingAgents | +5,315 | 複数LLMによる分析・判断の研究枠組み |
| 2 | day-trader-skill | +2,832 | 日中売買の調査・計画を支援するスキル |
| 3 | last30days-skill | +809 | 最近の話題・反応の調査 |
| 4 | Vibe-Trading | +779 | 自然言語から研究・検証・取引を扱う基盤 |
| 5 | Kronos | +773 | ローソク足系列の予測モデル |
| 6 | trader-skill | +479 | ポートフォリオ・開示資料を使うスキル |
| 7 | freqtrade | +341 | 暗号資産戦略の検証・取引基盤 |
| 8 | daily_stock_analysis | +337 | 株式分析レポート・通知 |
| 9 | OpenBB | +323 | 金融データの取得・統合基盤 |
| 10 | tick-stock-panel | +322 | 中国A株の研究・監視ワークベンチ |

数値は投稿時点の主張の転記であり、現在値ではない。

## 詳細

- [エージェントと取引基盤](agents-and-execution.md)：TradingAgents、Vibe-Trading、freqtrade
- [スキルと調査支援](skills-and-research.md)：day-trader-skill、trader-skill、last30days-skill
- [予測・データ・分析画面](forecasting-and-data.md)：Kronos、OpenBB、daily_stock_analysis、tick-stock-panel

## 比較する順番（提案）

まず「情報収集」「判断」「注文執行」のどこを改善したいかを決める。取引自動化なら、LLMの説明の巧さより、時点整合、コスト込みの検証、注文上限・停止条件・照合の分離を先に調べる。予測モデルなら、予測誤差と売買損益を別に評価する。

既存の [Hyperliquid AIトレーダー検証](../../../projects/bot-research/hyperliquid-ai-trader.md) では、LLM提案と固定リスクエンジンの分離、単発評価と口座の継続運用の区別、コスト込み損益が課題になっている。本一覧は比較対象の探索に使えるが、各ツールの採用や接続を決定したものではない。市場・取引所・データ条件が違うため、そのまま性能比較はできない。

本調査ではインストール、APIキー登録、ブローカー接続、発注をしていない。収益性・安全性・適法性を保証する資料ではない。

[トレードへ戻る](../index.md)
