---
id: 971e1877-fb15-452d-b188-b0da8e27c949
title: "R&D-Agent-Quant：因子とモデルを一緒に改善する"
category: research
tags: ["ai", "agent", "self-improvement", "quant", "workflow"]
status: approved
visibility: public
created: 2026-11-12
updated: 2026-11-20
evidence: mixed
---

# R&D-Agent-Quant：因子とモデルを一緒に改善する

実験の履歴を使いながら、予測に使う因子と予測モデルを反復して改善する研究です。

## 論文の構成

R&D-Agent(Q)は、研究開発を五つの役割へ分けます。

| 役割 | 主な仕事 |
| --- | --- |
| Specification | データ・出力・実行環境の条件を定める |
| Synthesis | 過去の実験から仮説と次の課題を作る |
| Implementation | Co-STEERでコードを実装する |
| Validation | 実行してバックテストする |
| Analysis | 結果を分析し、次の探索へ返す |

仮説・実装・結果を保存し、因子とモデルのどちらを改善するかも選びます。著者は、因子数を減らしつつ年率リターンを改善した実験を報告しています。一方、バッチ処理による設計は高頻度の市場変化への対応に制約があるとしています。[第2節、実験、付録F.2](https://arxiv.org/html/2505.15155v2)

## 評価について併読する資料

[AutoScientist-Quant](autoscientist-quant.md)の著者は、探索のフィードバックと最終評価の期間が重なる問題を指摘しています。これは後続論文側の調査・判断であり、このWikiでは実装を監査していません。性能値を比較するときは、両論文のデータ分割と評価コードを確認する必要があります。[AutoScientist-Quant第1.2節、第3.3節](https://arxiv.org/html/2608.28632v2)

## 因子とモデルのどちらを改善するか

因子を探しても予測・売買の成績が伸びない研究で、入力因子と予測モデルをそれぞれ改善候補として調べる設計が参考になります。因子のみ、モデルのみ、両方を変更する比較を置くことで、どの変更が寄与したかを調べられます。

[EvoQuantLab適応](../../../projects/bot-research/evoquantlab.md)は因子探索の効果を調べた例なので、共同最適化へ研究を広げる際の比較対象になります。ただし、評価期間を分離する設計も含めて新しい実験として組む必要があり、既存の結果から共同最適化の有効性が分かるわけではありません。この組み合わせは未検証です。

## 出典と確認記録

- 原題：R&D-Agent-Quant: A Multi-Agent Framework for Data-Centric Factors and Model Joint Optimization
- 著者：Yuante Liほか
- 対象版：arXiv:2505.15155v2、2025-09-25改訂。確認日：2026-11-12
- [概要・版情報](https://arxiv.org/abs/2505.15155v2)、[本文](https://arxiv.org/html/2505.15155v2)、[著者の実装リポジトリ](https://github.com/microsoft/RD-Agent)
- 確認範囲：論文の構成、実験、付録の限界。コード監査・実行・取引成績の追試は未実施

[資料一覧へ戻る](index.md)
