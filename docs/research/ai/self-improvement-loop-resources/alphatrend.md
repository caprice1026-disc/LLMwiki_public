---
id: 5651d084-b21c-4a66-ac40-d324da18b384
title: "AlphaTrend：工程を固定したエージェント研究"
category: research
tags: ["ai", "agent", "self-improvement", "quant", "workflow"]
status: approved
visibility: public
created: 2026-11-12
updated: 2026-11-20
evidence: mixed
---

# AlphaTrend：工程を固定したエージェント研究

特定の研究課題に合わせ、実行前に工程と情報の流れを定める設計を学ぶ資料です。

## 資料の要点

Man GroupのAlphaTrendは、トレンド追随シグナルの研究を、提案・実装・検証などの工程に分けます。それぞれの工程で扱う文脈を絞り、前工程の出力を次へ渡します。同じ課題への複数回の問い合わせで候補を広げ、食い違いも確認します。

検証では、既知の改善案、劣ると想定する案、結果が未知の広い案を入力し、結論を比較しています。良い案を見つける能力と、改善しない案を退ける能力の両方を確かめる構成です。著者は、多重検定への対処や、人による問いの設計・解釈も必要だと述べています。[解説本文](https://www.man.com/insights/alphatrend-agentic-research-workflows)

## 報告を読む際の範囲

掲載成績は説明用のシミュレーションです。実運用成績として扱わず、このWikiでも再計算していません。ワークフロー全体を自動で書き換える仕組みまで実証した資料とは読み取れません。[実験と結論](https://www.man.com/insights/alphatrend-agentic-research-workflows)

## シグナル研究の評価に使うなら

[BTC先物の相場局面分析](../../../projects/bot-research/binance-btc-regimes.md)では、局面を分類できても、売買ルールの改善は確認できていません。こうした課題では、分類の実装確認と、分類を売買に使った場合の評価を別工程にする設計が参考になります。

組み合わせる案として、過去に改善しなかった条件も評価工程へ渡し、エージェントがその案を適切に棄却できるか確かめられます。自動生成した提案をすべて好意的に評価してしまう仕組みの点検に役立つ可能性がありますが、この研究での接続・検証は未実施です。

## 出典と確認記録

- 原題：A Trend Following Deep Dive: AlphaTrend and Agentic Research Workflows
- 著者：Martin Luk、Tarek Abou Zeid、Otto van Hemert / Man Group
- 公開日：2026-02-11。確認日：2026-11-12
- [原資料](https://www.man.com/insights/alphatrend-agentic-research-workflows)。確認範囲：構成・3種の実験・研究実務への示唆の本文。実験の再実行と図の数値の再計算は未実施

[資料一覧へ戻る](index.md)
