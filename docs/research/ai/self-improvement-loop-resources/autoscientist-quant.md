---
id: e76f93aa-6ebd-4d3c-b8b3-2703d684441e
title: "AutoScientist-Quant：予算に応じて探索を変える"
category: research
tags: ["ai", "agent", "self-improvement", "quant", "evaluation"]
status: approved
visibility: public
created: 2026-11-12
updated: 2026-11-20
evidence: mixed
---

# AutoScientist-Quant：予算に応じて探索を変える

残りの探索予算と、それまでの実験結果を基に、次に何を試すかを変える研究です。

## 論文の要点

AutoScientist-Quantは、因子の発見、因子集合の選別、予測モデルの探索を同じ制御の仕組みで扱います。実験の履歴を共有し、各反復で改善・組合せ・方向転換・停止から次の行動を選びます。生成数や展開する過去の実験も、残予算に応じて決めます。[方法：第2節](https://arxiv.org/html/2608.28632v2)

評価設計では、学習・検証・探索へのフィードバック・最終テストを分離しています。著者は、従来の評価コードに二つの先読み問題があったと報告し、修正後に比較しています。第3.3節では、R&D-Agent-Quantについて、探索のフィードバックと報告対象の期間が重なるという理由で比較対象から除外しています。[動機・評価設計：第1.2節、第3節](https://arxiv.org/html/2608.28632v2)

## 確認できたことと未検証

日次株式データによるバックテストと、構成要素を外す比較実験が掲載されています。収益性や他手法の問題点は著者の報告として読み、コード・データの監査や追試は行っていません。探索用評価と最終テストの重複に関する指摘も、このWikiで確定させた結論ではありません。[論文v2](https://arxiv.org/abs/2608.28632v2)

## 因子探索との組み合わせ

[EvoQuantLab適応](../../../projects/bot-research/evoquantlab.md)では、探索配分を変える方式がランダム探索などへの優位性を示せませんでした。AutoScientist-Quantの予算配分や方向転換を、探索方式の比較候補にする案があります。

その際は、既存研究にある同じ評価回数の対照と、探索後に候補を固定してテストする手順を使えます。探索制御の効果と、試行数を増やした効果を区別する比較に役立ちます。両者の接続や再実験は未実施で、日次株式とBTC/ETHの時間足では入力や評価条件も合わせ直す必要があります。

[R&D-Agent-Quantのページ](rd-agent-quant.md)と併読すると、工程の反復と、探索そのものの制御を比較できます。

## 出典と確認記録

- 原題：AutoScientist-Quant: Self-Evolving Coding Agents for Automatic Research in Quantitative Investment
- 著者：Zongqian Liほか
- 対象版：arXiv:2608.28632v2、2026-09-01改訂。確認日：2026-11-12
- [概要・版情報](https://arxiv.org/abs/2608.28632v2)、[本文](https://arxiv.org/html/2608.28632v2)
- 確認範囲：方法、評価設計、主結果と構成要素の比較。再現状態：未実行

[資料一覧へ戻る](index.md)
