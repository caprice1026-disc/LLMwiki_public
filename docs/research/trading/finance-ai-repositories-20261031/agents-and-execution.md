---
id: 3891662e-bec5-4c70-a914-7999fa7736ad
title: "エージェントと取引基盤の比較"
category: research
tags: ["trading", "ai", "github"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# エージェントと取引基盤の比較

確認日：2026年11月13日。以下の機能は公式READMEの記述を確認したもの。実装動作や収益性は再現していない。

## TradingAgents

[TauricResearch/TradingAgents のREADME](https://github.com/TauricResearch/TradingAgents/blob/9fa1196fffbcfd9de5146d2dd2869df84ab99838/README.md)

ファンダメンタル・ニュース・センチメント・テクニカルの分析担当、強気／弱気の研究担当、トレーダー、リスク管理を組み合わせる研究フレームワーク。複数役割の議論を意思決定につなぐ設計が中心で、役割数が多いこと自体は予測精度の証拠にならない。

READMEの更新履歴には、未来の開示情報の混入や評価価格の時点に関する修正がある。過去の成績を見るときは対象commitと評価方法を合わせる必要がある。論文へのリンクはあるが、本調査では論文の実験を精読・再現していない。

## Vibe-Trading

[HKUDS/Vibe-Trading のREADME](https://github.com/HKUDS/Vibe-Trading/blob/283e300e407a94eeaa82821f791f83a969b11dc1/README.md)

会話から調査、戦略検証、ペーパー取引へ進める基盤。現在のREADMEは、権限・制約を設定したライブ取引経路も説明している。元投稿がペーパー取引を紹介していても、「実資金を扱えないツール」とは解釈しない。

研究、読み取り専用、ペーパー、ライブを区別し、導入時は使用版と実行モードを確認する必要がある。mainの機能と配布版に差があり得るため、READMEの宣伝文句だけで運用条件を判断しない。

## freqtrade

[freqtrade/freqtrade のREADME](https://github.com/freqtrade/freqtrade/blob/5197bedab82559fac6be6c1539c64b94368fb91c/README.md)

暗号資産向けの戦略実装、バックテスト、最適化、取引、監視を扱う基盤。FreqAIは機械学習関連の機能であり、LLMの多人数討論と同じ方式ではない。READMEには先読みバイアスを調べる `lookahead-analysis` などの検証コマンドもある。

バックテストと実取引の差を埋める保証はない。対応市場、足の粒度、約定仮定、手数料、スリッページをそろえ、dry-runとライブを明確に区別する。

## 既存研究と組み合わせるなら（提案）

[Hyperliquid AIトレーダー検証](../../../projects/bot-research/hyperliquid-ai-trader.md) の固定リスク管理を比較軸にする。LLM判断部分だけでなく、未来情報を排除した入力、注文承認、部分約定、残高照合、停止条件を別々に評価する。紹介リポジトリが既存のHyperliquid構成へそのまま接続できるとは確認していない。

[一覧へ戻る](index.md)
