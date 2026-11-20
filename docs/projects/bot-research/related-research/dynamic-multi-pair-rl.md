---
id: 25b298cf-9b41-4cb8-b3ea-807b1eb31788
title: "Dynamic Multi-Pair Trading：RLのseed依存性と外側のリスク制御"
category: research-review
tags: ["reinforcement-learning", "pair-trading", "binance", "risk-management"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# Dynamic Multi-Pair Trading：RLのseed依存性と外側のリスク制御

## 原論文で確認したこと

確認日：2026-11-13。現行v3は10月31日改訂。Binance USD-Mの1時間足を使い、2024年に学習、2025年に評価した。統計的なペア選定にPPO-LSTMを重ね、退出の制約を外側のコードで強制する。学習は1倍、評価は10倍で、方策の入力に証拠金状態はない。[原論文v3](https://arxiv.org/html/2606.04574v3)

| seed | 著者報告CAGR | 最大DD |
|---|---:|---:|
| 0 | 33.46% | 42.50% |
| 1 | 48.69% | 47.95% |
| 42 | 199.45% | 35.27% |
| 100 | −3.00% | 42.48% |
| 999 | 43.20% | 59.11% |

Sharpe比較のp＝0.0603は、seed42と基準戦略の比較であり、5seed平均の検定ではない。95%区間はゼロを含み、多重比較も未補正。「5%未達」はv2にも記載済みだった。片道0／5／10bpでCAGRが446.83／199.45／63.29%となる費用試験もseed42に限られる。

## 独自検証で確認したこと

著者の表を再集計すると、平均64.36%に対し中央値43.20%、最高seedを除く平均30.59%。基準戦略は30.40%だった。除外平均は一つの結果への依存を見る記述値であり、優位性検定ではない。Wiki化では保存済みの計算を参照し、再学習はしていない。[算術再集計](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_review_20261113/results/pair_seed_arithmetic.json)

公開コードの年率Sharpeは「CAGR−無リスク金利」を年率変動率で割る定義で、通常の算術平均超過収益によるSharpeとは直接比較できない。[固定版指標実装](https://github.com/damianlebiedz/pair-trading-with-rl/blob/2caba40a838dbc8f7cba02348b483913b7b32821/modules/performance/stats.py)

## 推論による応用

[Hyperliquid AI Trader](../hyperliquid-ai-trader.md)の固定Risk Engineと同様に、サイズ・損切り・清算余裕を学習器の外で制限する設計は参考になる。移植時は両脚のFundingと片脚だけの約定を扱い、平均だけでなく最悪seedを採用審査に含める。

## 未検証・制約

原論文はFunding、実スプレッド、部分約定、遅延を未実装。清算も割当証拠金の100%損失による代用である。約4.60GBの保存モデル・結果は取得せず、5分足への移植も未検証。確認したrepoの6月17日commitとv3の厳密な対応は未確認で、コードは研究・教育用途に限られる。[公式README](https://github.com/damianlebiedz/pair-trading-with-rl/blob/2caba40a838dbc8f7cba02348b483913b7b32821/README.md)・[保存成果物](https://zenodo.org/records/20355140)

## ユーザーの決定・関連記事

2026-11-13の依頼はPrivate Wikiへの記録。売買方策の採用は未決定である。[検証の追補](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_review_20261113/RESEARCH_SUMMARY.md)・[関連研究一覧](index.md)
