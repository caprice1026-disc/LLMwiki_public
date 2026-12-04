---
id: d0636294-cc36-42f7-94ba-b4c0aabcfefe
title: "ArkBench：到達度と選択の組み合わせを別々に測る"
category: ai-trpg-research
tags: ["ai-trpg", "agents", "evaluation"]
status: approved
visibility: public
created: 2026-12-04
updated: 2026-12-04
evidence: mixed
---

# ArkBench：到達度と選択の組み合わせを別々に測る

ArkBench: Can Agents Discover Synergy in Combinatorial Decision Spaces?（arXiv初回版提出日 2026-12-01 UTC）

## 研究結果と限界

Arknightsを基にしたシミュレータで、エージェントが編成と配置を選び、戦闘はシミュレータが解決する。8モデル・難易度12の112エピソードを評価した。平均到達ラウンドが同じ13.12の2モデルでも、熟練者の編成記録を基準にした組み合わせスコアは0.1070と0.0531だった。最終戦に到達して目標を達成できなかった59件のうち43件では、敵の突破はゼロだった。

熟練者がよく使う組み合わせへの近さは、戦略の最適性を保証しない。操作主体は各回1エージェントで、複数のLLM間の協調能力は直接測っていない。基礎シミュレータは公開されているが、研究固有の評価コードとデータの公開先は確認できていない。

## AI_RPGでの比較案（未検証）

交渉による解決を含む小さなシナリオで、結末分類と、各Actionの時点での前提充足を別々に採点する。例えば「証文を示して通行する」なら、提示時点で証文を所持していたかをEvent列で照合する。正当に成立した別経路や撤退もその結末として扱い、作者の想定手順との一致を得点にしない。

## 出典

2026-12-04確認。数値は著者報告で、独立した追試は未実施。[論文本体 v1](https://arxiv.org/html/2612.00888v1)・[提出履歴](https://arxiv.org/abs/2612.00888)・[基礎シミュレータ（GitHub）](https://github.com/sganggs/Stronghold-Protocol)

[関連研究へ戻る](index.md)
