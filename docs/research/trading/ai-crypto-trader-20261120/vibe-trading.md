---
id: aa3faf78-6394-4e49-98df-ef0fdccc81df
title: "Vibe-Trading：研究状態・注文復旧と論文からの版差"
category: research
tags: ["llm", "trading", "provenance", "risk-management", "recovery"]
status: approved
visibility: public
created: 2026-11-21
updated: 2026-11-21
evidence: mixed
---

# Vibe-Trading：研究状態・注文復旧と論文からの版差

**参考になるのは、研究記録の識別と、結果不明の注文を再送せず照合する設計である。収益優位性を示す研究ではない。** 確認日2026-11-21。論文は11月18日UTC公開のv1、コードは11月20日の `25c89a0aa21d72d9eb2303c14f6c1524dd8aed1e` に固定した。[原論文v1](https://arxiv.org/html/2611.24845v1)・[確認commit](https://github.com/HKUDS/Vibe-Trading/commit/25c89a0aa21d72d9eb2303c14f6c1524dd8aed1e)

## 原論文の著者結果

DeepSeek-V4.1-Flashによる合成入力のオプション価格計算と歴史VaRを各2回、計4試行で評価した。保存数値と30件の成果物検査は成功したが、最終回答は完全回答1、数値削除2、拒否1。オプション報告2件にはthetaの時間単位の誤りが残った。別に固定24主張の根拠検査と、ネット接続を無効にした250境界ケース・812サブシステム検査の成功を報告する。812件は10月13日のソース、250件は11月14日の検査である。いずれも著者報告で、今回再実行していない。[実験§4](https://arxiv.org/html/2611.24845v1#S4)

株式・暗号資産の売買利益、独立した市場評価期間、LLM生成戦略の収益改善は、この4試行からは評価できない。

## 現行コードの静的確認と版差

最も重要な違いは数値検証の位置にある。論文は回答前の検証と修正・削除・拒否を説明するが、確認したコードでは数値診断がオフラインへ分離され、実行時の回答書換えは行わない。11月13日の変更であり、論文提出より前である。論文の評価対象に対応する完全なcommitは確認できず、現在のコードが論文と同じ回答検証を行うとは扱わない。[評価器README](https://github.com/HKUDS/Vibe-Trading/blob/25c89a0aa21d72d9eb2303c14f6c1524dd8aed1e/agent/evals/harness/README.md)・[変更commit](https://github.com/HKUDS/Vibe-Trading/commit/581d75e8782db70a6197a058ff6e27c78adc6791)

戦略の変更版は親IDを記録しつつ、親の検証状態・承認者・実績を引き継がず未検証に戻す。変更版固有のrunとコード・設定のhashを結び付け、親の成績を子の根拠に流用しない実装を確認した。[戦略派生処理](https://github.com/HKUDS/Vibe-Trading/blob/25c89a0aa21d72d9eb2303c14f6c1524dd8aed1e/agent/src/strategy_store/adaptation.py)・[runの照合](https://github.com/HKUDS/Vibe-Trading/blob/25c89a0aa21d72d9eb2303c14f6c1524dd8aed1e/agent/src/strategy_discovery/adaptation_workflow.py)

Research Labには、保存戦略とOHLCVを固定し、学習区間で選んだパラメータを保存してからOOSへ進める機能がある。最大12候補・12foldと任意の最終holdoutを備えるが、任意Pythonの窓内先読みやLLMの既知情報、別studyでのholdout再利用を防ぐ保証ではない。[Research Lab仕様](https://github.com/HKUDS/Vibe-Trading/blob/25c89a0aa21d72d9eb2303c14f6c1524dd8aed1e/guides/research-lab.md)

## 費用・清算・復旧の実装範囲

暗号資産エンジンには手数料、スリッページ、Funding、清算の実装がある。通常設定のFundingは固定値で、`perpetual_strict` は既定無効。strictではデータ由来Funding、execution価格とmark価格の分離、維持証拠金階層、isolated/crossの清算判定を使う。ただし注文証拠金を扱わず、足内の高安到達順序も不明で、Binance清算エンジンの同一再現ではないと明記する。[crypto engine](https://github.com/HKUDS/Vibe-Trading/blob/25c89a0aa21d72d9eb2303c14f6c1524dd8aed1e/agent/backtest/engines/crypto.py)・[記録する仮定](https://github.com/HKUDS/Vibe-Trading/blob/25c89a0aa21d72d9eb2303c14f6c1524dd8aed1e/agent/backtest/perpetual_evidence.py)

Alpaca経路では、発注前にclient order ID付きのpending状態を保存する。応答不明を失敗と断定せず、新規注文を遮断して注文・建玉の記録と照合する。今回はコードと模擬テストの読解であり、Hyperliquidの部分約定・TP/SL・再起動復旧の実証ではない。公式READMEも実ブローカー口座での検証未実施を明記する。[注文ゲート](https://github.com/HKUDS/Vibe-Trading/blob/25c89a0aa21d72d9eb2303c14f6c1524dd8aed1e/agent/src/live/sdk_order_gate.py)・[README](https://github.com/HKUDS/Vibe-Trading/blob/25c89a0aa21d72d9eb2303c14f6c1524dd8aed1e/README.md)

## 未検証・ユーザーの決定

今回はPrivate Wiki文書の作成のみ。学習、バックテスト、著者テストの再実行、障害注入、ブローカー接続は未実施で、売買方策の採用は未決定である。評価器・fixtureは公開されているが、論文の全4試行の入力・trace・最終回答をまとめた完全な配布bundleは確認できなかった。

## 推論による応用と関連記事

戦略版・注文意図・約定を結ぶ識別情報は、既存Hyperliquid botの監査と復旧試験へ応用する候補になる。具体的な比較条件は、著者の実証とは分けて[未実施の実験案](experiments.md)に整理した。本記事は[11月13日のREADME紹介](../finance-ai-repositories-20261031/agents-and-execution.md)を残したうえで、論文と別commitを確認した追補である。

[比較・確認結果へ戻る](index.md)
