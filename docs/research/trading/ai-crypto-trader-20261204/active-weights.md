---
id: 4ec83132-bce8-4848-8f16-13d76a45aa4e
title: "Active Weights：基準配分への修正をRLで学ぶ"
category: research-review
tags: ["reinforcement-learning", "portfolio", "benchmark", "crypto"]
status: approved
visibility: public
created: 2026-12-04
updated: 2026-12-04
evidence: mixed
---

# Active Weights：基準配分への修正をRLで学ぶ

基準戦略への修正だけを学習する設計は、既存戦略にRLを追加する際の比較候補になる。暗号資産への効果は未確認。原著はRosalerほかの *Reinforcement Learning of Active Weights for Portfolio Optimization*、2026-12-02提出のv1。確認日：2026-12-04。[原論文の登録情報](https://arxiv.org/abs/2612.04137v1)

## 著者が報告した結果

11セクターETFを2018-07-02〜2026-09-25の9窓で評価。PPOは各窓直前の8年を学習6年・選択2年に分け、3 seedの配分を平均する。基準は過去126日回帰によるSPY代理配分、または等配分。基準への修正量を学び、報酬にはdifferential information ratioを使う。[方法§5](https://arxiv.org/html/2612.04137v1#S5)

| SPY total returnに対する費用控除後の指標 | PPO | MVO |
| --- | ---: | ---: |
| 年率active return | 1.87% | 0.15% |
| 年率information ratio | 0.587 | 0.078 |

表は著者の表2B。active returnは基準との差で、口座の総収益率ではない。3 seedも独立した市場実験3件を意味しない。[結果・表2](https://arxiv.org/html/2612.04137v1#S6)

費用式は2bp×active weight変更量のL1。評価時はPPO・MVOとも月次の変更上限5%、PPO訓練時は日次0.25%。5%は実現回転率や各資産の修正幅ではない。MVOは初回前4年で時定数7候補を選び、PPOとは再調整条件が異なる。[費用式・方法](https://arxiv.org/html/2612.04137v1#S5)

## 今回の照合と未検証

本文・表の静的確認までで、学習・バックテストは再実行していない。公式コード、RLの出力制約の詳細、5%上限の厳密な計算法、価格変動による配分ずれの費用処理は確認できなかった。探索総数や統計的有意性も確定できず、この表だけで収益優位性を採用判断へ結びつけない。

訓練用のXLRE・XLC前史は2016年末の構成銘柄で補完しており、各過去時点の構成ではない。評価期間の実ETFデータと、この訓練データの制約を分けて読む。[データ構築](https://arxiv.org/html/2612.04137v1#S5)

## 応用案とユーザーの決定

以下は独自の提案である。Hyperliquidの5分判断では、LLMが基準建玉を決め、RLが制限内の修正を提案する比較が考えられる。基準単独の成績と差分を測り、Funding・清算・遅延を含む同じ条件で評価する必要がある。この方式の有益性はまだ試していない。

[Hard to Fool](../../../projects/bot-research/related-research/hard-to-fool.md)の固定審査を合わせて読むと、修正方式を採用する前に探索数と未使用期間を定める理由を確認できる。具体的な比較条件は[検証案](experiments.md)へ進む。

2026-12-04のユーザー決定はPublic Wikiへの整理とmainへの反映。本番戦略の採用や実注文を決定したものではない。

[今週の研究一覧へ戻る](index.md)
