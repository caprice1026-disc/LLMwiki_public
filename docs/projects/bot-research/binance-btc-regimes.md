---
id: 622bdca9-6cc1-47f4-a72b-7dd620e4896d
title: "BTC先物の相場局面分析：分類できても売買の優位性とは限らない"
category: bot-research
tags: ["btc", "binance", "hmm", "walk-forward", "data-quality"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-11-20
evidence: mixed
---

# BTC先物の相場局面分析

この研究から残す知見は、**相場の局面を分けるモデルと、利益を生む売買ルールは別に評価する必要がある**という点。HMMは時系列の状態遷移、GMMは特徴量の分布から相場を分類するが、分類結果で単純な売買を制限しても、保存済みの比較では改善を確認できなかった。[結果の解釈](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/binance-btcusdt-futures-research/results/eda_interpretation.md)

## 原資料で確認した結果

対象はBinance BTCUSDT無期限先物。以下の数値は保存済みレポートの記録であり、今回のWiki取込で計算を再実行したものではない。資料確認日は2026-11-11。

| 項目 | 保存済みレポートの条件・結果 |
| --- | --- |
| 分析入力 | 1時間足・日足は2020-01-01〜2026-08-16、15分足は2025-08-17〜2026-08-16 |
| 全期間を使った説明用の分類 | HMMは3状態、GMMは4状態。将来を含むため売買成績の根拠にしない |
| 時系列順の検証 | 過去730日で月次再学習、39,791時点。記録上の直接的な将来参照違反は0 |
| 診断戦略の比較 | 2022-02-01〜2026-08-16、建玉変更ごと5bpで、保有継続+63.0%、単純トレンド−40.3%、単純平均回帰−99.1% |
| データ不足 | Metricsは期待105,120本中105,113本。Fundingは2026-07-31まで。実清算履歴とCME価格は未取得 |

診断戦略はスリッページ・約定不能・建玉上限などを含まない。保有継続も最大ドローダウン約67.4%であり、比較で上回ったことを採用の推奨と解釈しない。[保存済みレポート](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/binance-btcusdt-futures-research/results/report.md)

## 次の研究に使える観察

急騰・急落後の単純な追随や、出来高増加だけによるブレイクアウトには明確な優位性が見られない。一方、成行買い比率の上位10%では次の1時間の平均リターンが約+0.065%、下位10%では約−0.073%だった。ただし同じデータで見つけた条件付きの差であり、独立期間で再確認する研究仮説にとどまる。局面分類も、方向予測より建玉量や停止条件の調整に使う案が元資料にある。[観察と次の仮説](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/binance-btcusdt-futures-research/results/eda_interpretation.md)

## 未解決の資料不整合と再開条件

同じcommitのREADMEと設定は2025-09-01〜2026-08-31の1年間を指定する一方、保存済みレポートは上表の別期間を扱う。READMEの再実行手順にも旧日付が残る。**上表は保存済み結果の要約であり、現在の設定でそのまま再現できるとは確認していない。** [README](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/binance-btcusdt-futures-research/README.md)、[設定](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/binance-btcusdt-futures-research/configs/research.json)

再開時は、まず入力・設定・結果manifestの対応を確定する。保存された検証JSONのsuccessは当時の監査結果であり、現在の設定との一致や今回の再現成功を意味しない。その後、独立期間で仮説を固定して、Fundingと執行費用を含めて検証する。[検証記録](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/binance-btcusdt-futures-research/results/verification.json)

## ユーザーの決定

今回の依頼は研究内容のPrivate Wikiへの取込。手法の採用や追加実験の実行は決まっていない。

[調査全体の案内](index.md) / [日次配分とリスク制御](swingguard.md)
