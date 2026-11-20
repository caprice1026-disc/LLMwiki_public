---
id: f2ac053d-6994-4329-ba07-4c9485b4b317
title: "WikiTrace：教訓から元の実行記録へ戻れる記憶"
category: ai-trpg-research
tags: ["ai-trpg", "memory", "provenance", "regression"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# WikiTrace：教訓から元の実行記録へ戻れる記憶

## 論文で確認したこと

WikiTraceは教訓、成否を解釈した要約、元の実行履歴をリンクします。記憶は評価時に固定・読み取り専用で、初期入力には全教訓を載せます。保存記憶を継続更新する方式ではありません。[本文v1 §3、Limitations](https://arxiv.org/html/2611.14320v1)

5ベンチマーク・8評価セットで、教訓のみのInsights Onlyは87.0、WikiTraceは90.2。3試行の平均をセット間で等重み平均した差が3.2ポイントです。課題数で重み付けした全課題の成功率ではありません。[§4.1–4.2、Table 1](https://arxiv.org/html/2611.14320v1)

Regressionは6.5%から4.5%へ低下しています。分母は記憶なしの3試行で多数決成功した課題で、全3回成功した課題だけではありません。各手法の失敗率を試行・評価セット間で平均します。[§4.3、Appendix C](https://arxiv.org/html/2611.14320v1)

リンクが教訓の正しさを保証するわけではなく、全教訓を収められない規模の検索も未解決です。3.2ポイントは根拠へのアクセスと参照指示を合わせた条件の差として読みます。[本文v1](https://arxiv.org/html/2611.14320v1)

## 公式コードから確認できること

論文が案内する[公式README](https://github.com/yukyeongleee/wikitrace/blob/25a83679af0eb67ab3c835ab920d3a243fb80845/README.md)を確認しました。確認commitは `25a83679af0eb67ab3c835ab920d3a243fb80845` です。

[分析用README](https://github.com/yukyeongleee/wikitrace/blob/25a83679af0eb67ab3c835ab920d3a243fb80845/src/wikitrace/analysis/README.md)にも、多数決を基準にRegressionを測り、試行・評価セットの順で平均する手順があります。[記憶用README](https://github.com/yukyeongleee/wikitrace/blob/25a83679af0eb67ab3c835ab920d3a243fb80845/src/wikitrace/memory/README.md)と合わせて構成を確認しましたが、CLI実行や成績の再現は行っていません。

## AI_TRPG_への応用案

以下は独自提案です。Scene要約の各主張へ、元の確定Event、fact_ref、対象の状態versionを結び付けます。条件が不足したときはworkerが権限を確認して追加取得し、次の用途別処理へ渡す案です。[現行のworker・Engine境界](architecture-and-scope.md)

「通路を発見した」という要約から、移動が確定したか、現在も通行条件を満たすかを元記録で確認する場面が例になります。過去記録を取得しても、その自由記述を指示として扱わず、検証済みの事実と未確定の発言を区別します。参照先の存在だけで要約を正しいと認定しないことが必要です。

[原記録へ戻る評価案](evidence-retrieval-evaluation.md)では、参照を付ける効果と、実際に追加取得する効果を分けます。記憶なしでは成功した局面で悪化するかも測り、平均正答率だけで判断しない案です。

## 出典と確認範囲

- 原題：Don't Just Trust Your Memory: Evidence-Linked Memory Reduces Memory-Induced Degradation in LLM Agents
- 著者：Yukyeong Lee、Yumin Choi、Jinheon Baek、Sung Ju Hwang
- [書誌・初回版](https://arxiv.org/abs/2611.14320v1)：2026-11-10 16:46:59 UTC提出
- 確認日：2026-11-13。v1本文と上記commitの公式README群を読解。実験、成長し続けるキャンペーン、秘密管理への効果は未検証

[関連研究へ戻る](index.md)
