---
id: 56713b33-b22a-4849-a4e9-64940e980a92
title: "長期記憶の書き込み方と検索方法の相性を測る"
category: ai-trpg-research
tags: ["ai-trpg", "agents", "evaluation"]
status: approved
visibility: public
created: 2026-12-03
updated: 2026-12-03
evidence: mixed
---

# 長期記憶の書き込み方と検索方法の相性を測る

Composing Independently Distilled Memory and Retrieval Policies for Long-Term Agents（初回版 2026-11-23）

## 論文で確認されたこと

記憶を書き込む方策と検索する方策を個別に小型モデルへ蒸留し、回答モデルを固定して組み合わせを比較した。LongMemEvalの対象部分では、蒸留した検索側への交換で、蒸留した書き込み側は63.05点から73.11点へ改善した。一方、Mem-alphaを使った書き込み側では36.23点から35.23点になった。同じ検索器を差し替えても効果の方向が変わった。

## AI_RPGで小さく試す案

書き込みを「Sceneの自由要約／人物・事実・Event参照を持つ記録」、検索を「文章類似度／人物と時点を指定」に分け、同じ履歴で4通りを比較する。必要なEventの取得率と、そのEventを使ってSceneGMが正しい行動を提案した割合を別々に数える。

回答モデル、閲覧権限、入力トークン予算を揃える。NPCが知り得ない事実は検索前に除外する。LongMemEvalで用いたのは3ユーザー・147問で、速度評価には回答生成が含まれない。TRPGへの転移と再現用コードの所在は今回未確認。

## 出典

2026-11-27に確認。論文の実験結果は著者報告で、追試は行っていない。[論文本体 v1](https://arxiv.org/html/2611.30230v1)・[書誌と版履歴](https://arxiv.org/abs/2611.30230)

[関連研究へ戻る](index.md)
