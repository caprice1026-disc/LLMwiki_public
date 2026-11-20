---
id: 1eb61564-ffe8-4073-a2b6-a15301902b38
title: "FIDES-Live：注文・約定・報告を別々に監査する"
category: research
tags: ["bot-research", "llm", "execution", "audit"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# FIDES-Live：注文・約定・報告を別々に監査する

説明が整っていても、注文が意図した制約を守るとは限らない。判断、約定記録、口座状態、事後報告を別々に照合する設計が参考になる。原論文と公開sourceの照合は2026-10-31、保存結果の再点検は2026-11-13。

## 原論文で確認した事項

10種類のLLM経路、7,299 account-roundを対象にした暗号資産スポットの監査。形式上の判断妥当性と報告正確性が高くても、注文提案時のリスク制約遵守には隔たりがあった。

| 指標 | 本文・公開表で確認した集計 |
| --- | ---: |
| 判断の形式的妥当性 | 7,052 / 7,244 = 97.35% |
| 事後報告の正確性 | 6,597 / 7,265 = 90.81% |
| 注文提案ありの制約遵守 | 176 / 281 = 62.63% |

最後の分母は、評価可能だった個々の制約であり、成功ラウンド数の割合ではない。指標間で分母が異なる点も維持して読む。

## この作業の独自検証

公開TeX表の算術を確認したが、原ログからは再構築できていない。別途、Binance価格100地点に3種類の停止を注入した模擬復旧試験を実施済み。約定記録で照合する方式は300ケースで、意図しない建玉とTP/SL欠落がともに0だった。無条件再発注は両方300件だった。

これは定義した故障に対する仕様確認であり、実運用の事故率や利益改善を測った結果ではない。11月13日は保存成果物を確認し、この300ケースの模擬実験は再実行していない。

## 推論による応用

発注前に注文IDを永続化し、注文、約定、キャンセル、保護注文を別イベントにする。再起動後は取引所の建玉と約定履歴を正として照合し、数量に合うTP/SLが揃うまで新規発注を止める。LLMの事後説明は照合対象として残す。

## 未検証・制約

論文は現物・ロング限定のローカル約定で、PerpのFunding、清算、実取引所約定を検証していない。公開source内には正規化監査データと分析コードが見つからなかった。独自試験もHyperliquid実API、cancel/fill競合、OCO、reduce-only、復旧時間は未検証。

## ユーザーの決定

Private Wikiへの研究整理とmainへの反映。戦略の本番採用・実注文は決定していない。

## 出典・関連記事

- [原論文v1](https://arxiv.org/html/2610.36476v1)
- [10月31日の照合・模擬復旧試験](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_validation_20261031/REPORT.md)
- [11月13日の再点検](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_review_20261113/RESEARCH_SUMMARY.md)
- [研究一覧](index.md)・[横断比較と検証範囲](comparison.md) — 監査の成功を収益性の証拠と混同しないために参照する。
