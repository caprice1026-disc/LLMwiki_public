---
id: 2bc751fe-9706-487f-98ab-57c082729152
title: "SwingGuard適応：配分生成前に口座リスクを渡す比較"
category: bot-research
tags: ["btc", "eth", "risk-management", "swingguard", "backtest"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-11-20
evidence: mixed
---

# SwingGuard適応

**口座リスクを日次配分の生成前にも渡す方式は、生成後だけ制御する方式より、この2期間では成績が良かった。** ただし保存成績は固定ルールによるもので、LLMの有効性を示した実験ではない。原論文のニュース等を価格特徴量に置き換えた適応版である。[研究の範囲](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/swingguard-research/README.md)

## 原資料で確認した比較

確認日2026-11-11。BinanceのBTC/ETH現物5分足を使用し、各期間・方式を10,000 USDTから開始。片道手数料10bpとスリッページ5bpを仮定する。日次の配分提案と、5分ごとの損失制御を分離している。API送信は0件。[条件と結果](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/swingguard-research/reports/report_ja.md)

| 方式 | 2024-08-01〜2025-02-01未満の収益 / 最大DD | 2025-02-01〜2025-08-01未満の収益 / 最大DD |
| --- | --- | --- |
| pre_risk：生成前後にリスクを反映 | +3.158% / 10.424% | +14.058% / 12.326% |
| post_only：生成後だけ制御 | −5.101% / 15.893% | +3.196% / 13.664% |
| uncontrolled：4状態の制御を無効化 | −2.453% / 22.969% | +17.577% / 17.475% |
| BTC/ETHを初期50/50で保有継続 | +29.911% / 28.484% | +12.191% / 42.701% |

DDは全期間の資産高値からの下落幅を正値で表示。uncontrolledにも共通の損切り・利確はあり、完全に制御なしという意味ではない。各方式は自分の口座リスクに応じて経路が変わるため、同じリスク情報の提示順だけを比較したものでもない。[比較の定義と表](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/swingguard-research/reports/report_ja.md)

## 再利用できる設計上の知見

日次提案の更新だけで保有時間や損切り基準をリセットしない。初回約定を基準にし、買い増し時の損切りを緩めず、部分決済後も基準を維持する。v2では日付境界の処理を修正し、前日最後の足の損失が日次リセットで消えないようにした。提案の遅延・無応答・不正応答にも期限を定め、更新待ちの間は買い増しを止める。[v2の契約](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/swingguard-research/README.md)

## 推測と未検証

生成前の口座情報が過大な配分を避ける助けになる可能性はあるが、LLMに置き換えた場合も同じ効果が出るかは未検証。リスク制御の停止基準12%は、全期間の最大DDを12%以下に保証する値ではない。5分足内の価格経路、板、最小注文額、市場インパクトも再現していない。

再開時は固定ルールの再現を先に確認し、LLM比較を別実験として扱う。過去期間を後年のモデルに評価させる場合、将来の価格をモデルが知っている可能性も残る。今回、実験やAPI呼出しは実行していない。[限界と検証記録](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/swingguard-research/README.md)

## ユーザーの決定

Private Wikiへの取込のみ。実取引やGemini比較の実行判断は未定。

[調査全体の案内](index.md) / [因子探索](evoquantlab.md) / [決済方策](exit-policy.md)
