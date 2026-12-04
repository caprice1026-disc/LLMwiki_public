---
id: 357608e2-3313-40d9-9d6e-d4182111c531
title: "Agent Control as Code：行動を確定する直前の条件検証"
category: ai-trpg-research
tags: ["ai-trpg", "agents", "evaluation"]
status: approved
visibility: public
created: 2026-12-04
updated: 2026-12-04
evidence: mixed
---

# Agent Control as Code：行動を確定する直前の条件検証

Agent Control as Code: A Declarative Specification for Cross-Plane Agent Governance（arXiv初回版提出日 2026-12-02 UTC）

## 研究結果と限界

強制ルール、委任範囲での必須条件、変更可能な選好、実行後の義務を書き分け、提案から状態変更の確定まで同じ契約で照合する。著者らの有限状態検証では、Cedarの判定が独立した期待値と6,144状態で一致した。実モデルの保存ログでは、文章で規則を示す条件でGPT-5.6が正当な処理を不要に上位判断へ回した19/25件が、事前判定を構造化して示す条件では0/25件になった。

一部の比較条件でモデルに渡した事実や使える操作が異なる。効果を表示形式だけに帰属することはできない。有限状態と単一ホスト中心の検証で、任意の分散環境での保証には追加の前提が要る。

## AI_RPGでの比較案（未検証）

確認後に所持品の所有者が変わる局面と、所持品も条件も変わらない対照例を作る。Applicationで提案時と実行直前の状態版・所有権・確認対象を照合し、許可したActionと確定Eventを対応づける。古い提案の誤採用と、有効な自由行動の誤拒否を別々に数える。出目・HP・在庫の結果はEngineが確定する。

## 出典

2026-12-04確認。数値は著者報告で、独立した追試は未実施。[論文本体 v1](https://arxiv.org/html/2612.03493v1)・[提出履歴](https://arxiv.org/abs/2612.03493)・[著者の参照実装と検証資材（GitHub）](https://github.com/openkedge/kedgespec)

[関連研究へ戻る](index.md)
