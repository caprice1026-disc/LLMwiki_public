---
id: 8fbf91c5-9497-4640-8069-b401011fb399
title: "Self-Context：要約から元のターンへ戻る"
category: ai-trpg-research
tags: ["ai-trpg", "agents", "evaluation"]
status: approved
visibility: public
created: 2026-12-04
updated: 2026-12-04
evidence: mixed
---

# Self-Context：要約から元のターンへ戻る

Self-Context: Graph-Based Context Self-Management for Long-Horizon Agents（arXiv初回版提出日 2026-12-01 UTC）

## 研究結果と限界

探索済みの手段や発見を作業用グラフに記録し、長い履歴はターン単位で要約する。元履歴を別に残すため、後から選んだターンを復元できる。Qwen3.8-27Bでは標準構成との比較で3課題の平均スコアが64.1%から69.8%に、Terminal-Bench 2.1の成功率が74.2%から82.0%に上がった。

検索・端末操作・業務課題の結果。グラフ操作の形式が正しくても、モデルが誤った発見を記録することがある。元履歴を戻せる量にも入力上限がある。公式実装にはAPIキー不要のデモがある。

## AI_RPGでの比較案（未検証）

20局面について、同じ入力予算で直近履歴、Scene要約、要約と参照先Eventを与える条件を比較する。例えば「扉を発見した」後の再開で、まだ通過していない扉の向こうにいると語る誤りを数える。Applicationが閲覧可能なEventだけを復元し、作業用の仮説と確定した位置を区別する。

## 出典

2026-12-04確認。数値は著者報告で、独立した追試は未実施。[論文本体 v1](https://arxiv.org/html/2612.01681v1)・[提出履歴](https://arxiv.org/abs/2612.01681)・[著者のコード・デモ（GitHub）](https://github.com/XMUDeepLIT/Self-Context)

[関連研究へ戻る](index.md)
