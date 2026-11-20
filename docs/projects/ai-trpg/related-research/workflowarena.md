---
id: 0df70d22-a83e-44c8-ab05-d8194f4cccdf
title: "WorkflowArena：計画する能力と実行する能力を分けて比較する"
category: ai-trpg-research
tags: ["ai-trpg", "agents", "orchestration", "evaluation"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# WorkflowArena：計画する能力と実行する能力を分けて比較する

## 論文で確認したこと

WorkflowArenaは145課題・8分野で、成果物と実行された分担を評価します。主評価は9モデル・25構成です。委任回数やworker数を増やすこと自体を成功とは扱いません。[本文v1 §3–4](https://arxiv.org/html/2611.12856v1)

実行モデルを固定する比較は全145課題ではなく、8分野の難しい32課題が対象です。計画を実行前に固定するstaticと、結果を見て修正できるdynamicを比べます。Opus 5.5（max effort）作成計画による4実行モデルの平均改善はstaticで6.41、dynamicで6.27スコア点で、自分で計画するSelf dynamicとの差です。成功率のポイント差ではありません。[§4.5、Table 2、Appendix E](https://arxiv.org/html/2611.12856v1)

各構成・課題は1試行。主比較にはモデルと実行基盤の違いが混ざります。転移実験でも作成者がworkerへの指示文を書くため、改善には分担構造と、説明で伝えた課題知識の効果が混ざる可能性があり、それぞれの寄与は分離できていません。[Limitations](https://arxiv.org/html/2611.12856v1)

## 公式プロジェクトと公開範囲

[公式プロジェクト](https://lab.einsia.ai/workflowarena/)から案内されるEinsia/WorkflowArenaを確認しました。確認commitは `637adecbe59ced8780279301de22b0f582495dea` です。

[固定版README](https://github.com/Einsia/WorkflowArena/blob/637adecbe59ced8780279301de22b0f582495dea/README.md)では、課題、評価器、準備・組立スクリプト、集計結果を公開する一方、実行framework、課題別の実験記録・提出物などはrelease対象外としています。公開物の存在から、全実験をそのまま再現できるとは判断しません。

[転移実験の説明](https://github.com/Einsia/WorkflowArena/blob/637adecbe59ced8780279301de22b0f582495dea/results/transfer/README.md)と[評価器の説明](https://github.com/Einsia/WorkflowArena/blob/637adecbe59ced8780279301de22b0f582495dea/evaluation/README.md)も参照しました。実行はしていません。

## AI_TRPG_への応用案

以下は独自提案です。SceneGM相当の実行側を固定してDirector相当の計画側だけを変え、逆に計画側を固定して実行側を変えると、どこに改善の余地があるかを比較できます。ただし、現行実装はworkerによる用途別処理で、本格的なDirector／SceneGM構成との違いを明記する必要があります。[現行設計との対応](architecture-and-scope.md)

比較では二つの問いを分けます。担当への説明内容と情報量をそろえ、順序・担当割当だけを変える比較は、手順の構造を調べるために使います。説明文も自由に作る比較は、指示の内容を含む計画全体の効果として扱います。両者を同じ結果として集計しない案です。

[原記録へ戻る評価](evidence-retrieval-evaluation.md)と組み合わせる場合は、まず計画側・実行側を固定して参照取得の効果を調べ、その後に計画の変更を試します。同時に変えると、判断が改善した理由が原記録の取得なのか、詳しい指示なのか分からなくなるためです。

TRPGでは成果物の完成度に相当する指標だけでなく、核心事実との整合性、秘密管理、プレイヤーの別解を許容する進行を評価する必要があります。これらへの効果や面白さは今回未検証です。

## 出典と確認範囲

- 原題：WorkflowArena: Benchmarking Executable Workflow Orchestration in LLM-Based Multi-Agent Systems
- 著者：Zheng Jiang、Fang Niu、Bo Pengほか
- [書誌・初回版](https://arxiv.org/abs/2611.12856v1)：2026-11-09 18:45:28 UTC提出。公式紹介ページの11月10日表記とは区別
- 確認日：2026-11-13。v1本文、公式プロジェクト、上記commitのREADME群を読解。再現実験・TRPG試遊は未実施

[関連研究へ戻る](index.md)
