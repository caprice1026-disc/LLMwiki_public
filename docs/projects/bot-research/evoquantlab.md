---
id: fdf066c2-c68a-423c-aa11-6bdd6a328f8d
title: "EvoQuantLab適応：因子探索の複雑さは優位性を保証しない"
category: bot-research
tags: ["btc", "eth", "factor-search", "selection-bias", "backtest"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-11-20
evidence: mixed
---

# EvoQuantLab適応

**探索方針を更新するGPは固定GPを上回ったが、ランダム探索・対照探索・保有継続を上回る優位性は示さなかった。** GPは数式を組み替えて因子を探す手法。この実装ではLLMを呼ばず、決定論的なルールで次の探索配分を変えている。原論文の完全再現でも、LLMの評価でもない。[結論と実験範囲](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/evoquantlab-research/README.md)

## 原資料で確認した結果

確認日2026-11-11。入力は[日次配分研究](swingguard.md)と共有するBTC/ETH現物5分足で、1時間足へ集約。訓練は2024-07-01〜2025-02-01、検証は2025年2〜4月、テストは5〜7月。境界でラベルの未来参照を避ける26時間の除外を置き、実際のテスト約定区間は2025-05-02 02:00〜2025-07-30 22:00 UTCとなる。[実験条件](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/evoquantlab-research/reports/report_ja.md)

5seedで各seed・各方式384評価、片道費用5bp、確定後さらに1時間待って約定する条件で、保存された候補の診断成績は次のとおり。

| 方式 | テスト純収益平均 |
| --- | ---: |
| 固定GP | +0.36% |
| 探索配分を更新するdual GP | +1.43% |
| ランダムな式の探索 | +1.95% |
| リターンをブロック単位で並べ替えるnoise GP | +5.39% |
| 初期50/50のBTC/ETH保有継続 | +62.44% |

探索方式は5seed平均、保有継続は1口座。候補の診断結果と、開発段階の採用基準に落ちたら現金を保つ方針は別である。両GPで2/5seedがゼロ取引であり、少額配分もある。平均の低DDや高Sharpeを、一つの実運用口座の性能と解釈しない。[結果表と解釈](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/evoquantlab-research/reports/report_ja.md)

## 次にも使える検証方法

探索には開発期間だけを渡し、候補・正規化係数・費用・遅延条件を凍結してからテストを開く。候補の選択後に、探索全体を同じ予算でやり直す対照も置く。noise探索の試行は5本だけで、診断p値の最小値は1/6。統計的有意性を主張できる規模ではない。[選択バイアスの検査](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/evoquantlab-research/reports/report_ja.md)

最初のテスト出力は、極小数量の移動をCSVから省いたため監査で停止した。出力処理だけを修正し、同じ凍結条件で技術的に再計算している。試行は計2回で、新しい独立した期間外実験ではない。全数量移動を記録した台帳の重要性が分かる事例として残す。[復旧の経緯](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/evoquantlab-research/reports/report_ja.md)

## 未検証と再開条件

2銘柄・約3か月のテストから、他期間や他資産への一般化は確認できない。最小注文額も未考慮で、極小約定が執行不能になる可能性がある。再開時は入力hashを照合し、同一条件の計算再現と、新しい未使用期間での仮説検証を分ける。今回の取込では計算を再実行していない。

## ユーザーの決定

Wikiへの記録のみ。探索手法の採用や追加実験は決まっていない。

[調査全体の案内](index.md) / [決済方策の比較](exit-policy.md)
