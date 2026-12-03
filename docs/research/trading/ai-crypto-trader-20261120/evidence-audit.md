---
id: 455a0333-8fc8-48e7-96b2-c8840d77a5e5
title: "Short Windows：LLM売買研究の評価条件を監査する"
category: research-review
tags: ["crypto", "llm", "backtest", "evidence-audit"]
status: approved
visibility: public
created: 2026-11-21
updated: 2026-11-21
evidence: mixed
---

# Short Windows：LLM売買研究の評価条件を監査する

LLM売買研究を読む際に、評価期間、費用、学習データとの重複、探索回数を確認するための文献監査である。個別戦略の失敗や、5分足Perpでの収益性を実証した研究ではない。確認日：2026-11-21。

## 一次資料で確認した著者の集計

対象はHenry Zhangの論文v1（2026-11-13提出）。著者が選定した233件の文献集から、所定テーマ、研究種別・収益指標、全文の取得可能性で91件を選んでいる。各論文の主実験を分類し、取引テストがある75件を中心に集計した。[本文v1・設計](https://arxiv.org/html/2611.18934v1#S2)

| 評価項目 | 著者報告の数値と分母 |
| --- | --- |
| 費用 | 取引テスト75件中、控除なしと分類38件、固定率30件、データに基づくspread・impact・borrow等7件 |
| 評価期間 | 期間記載69件の中央値12か月。6か月以下は18件 |
| 学習カットオフ | テストより前と確認できない51件中50件で、cutoff後評価・live/forward評価・時系列整合モデルのいずれも確認されない |
| 探索と多重比較 | 75件中、試行数報告または補正あり30件。そのうち多重比較補正あり7件 |

数値は[本文の結果](https://arxiv.org/html/2611.18934v1#S3)と[公開された保存集計](https://github.com/henryzhangpku/llm-trading-evidence-audit/blob/6b352ee7ebbc44b89d4ec4d189f248cbb1034dc7/results.json)を照合した。試行数にはseed反復も含まれ、探索した設定数と同じ意味ではない。cutoffの51件は、前後関係が「テストより前ではない」22件と、本文から不明な29件の合計である。

分類ルールは本文だけを根拠とし、主実験で費用を控除した明示がなければ `none`、cutoffを判定できなければ `unknown` とする。従って、費用の分類は実装を直接検査した結果ではなく、98%という割合も漏洩の発生率ではない。[固定した分類ルール](https://github.com/henryzhangpku/llm-trading-evidence-audit/blob/6b352ee7ebbc44b89d4ec4d189f248cbb1034dc7/RUBRIC.md)

## 著者の評価と限界

短い評価期間とcutoff対策不足についての仮説は支持された。一方、headline Sharpeを解析できた13件では、評価期間との関連は片側p約0.365、費用あり11件となし2件の比較はp約0.103で、有意な関連を検出できなかった。費用や期間が成績差を生んだという因果効果は示していない。[保存された仮説検定結果](https://github.com/henryzhangpku/llm-trading-evidence-audit/blob/6b352ee7ebbc44b89d4ec4d189f248cbb1034dc7/results.json)

母集団は系統的検索で集めた全研究ではなく、割合を分野全体へそのまま一般化できない。分類はLLMが行い、別のLLMによる盲検の再分類は18件。引用が原文中にあることを確かめても、分類判断の正しさまでは保証しない。[本文の限界](https://arxiv.org/html/2611.18934v1#S5)

事前登録については、公開READMEが、私的作業リポジトリの最初の履歴を元の日付で再現し、元のcommit hashは非公開と説明している。公開資料の存在は確認したが、分類前に計画が固定されていたことの外部からの独立検証は今回できていない。全文コーパスも同梱されず、取得しなければ引用検査はskipされる。[公開履歴と再計算条件](https://github.com/henryzhangpku/llm-trading-evidence-audit/blob/6b352ee7ebbc44b89d4ec4d189f248cbb1034dc7/README.md)

## 評価設計への使い方

著者は、評価日付と資産数、モデルとcutoff、費用モデルと損益分岐費用、探索した戦略・prompt・設定数、多重比較を考慮した統計、benchmark相対または構成を合わせた対照、の6項目を報告するよう提案している。[本文の報告要件](https://arxiv.org/html/2611.18934v1#S4)

ここからの応用は推論である。[Hard to Fool](../../../projects/bot-research/related-research/hard-to-fool.md)の採用審査と組み合わせ、建玉状態・許容帯や模倣学習の比較条件を開発期間で固定し、設定探索数を記録して未使用期間へ進む。cutoffが不明なLLMによる過去相場評価では、期間を分割しただけで事前学習由来の記憶まで排除できたとはしない。[既存のBinance検証](../../../projects/bot-research/related-research/comparison.md)も、事後検査と未使用期間の確認を分ける先例になる。今回、これらの応用効果を試してはいない。

## 今回の確認範囲とユーザーの決定

2026-11-21の依頼はPrivate Wikiへの研究整理である。本文v1、公開分類ルール、事前計画、README、保存JSON、集計コードを静的に照合した。確認した公式実装はcommit `6b352ee7ebbc44b89d4ec4d189f248cbb1034dc7` に固定した。[公式資料一式](https://github.com/henryzhangpku/llm-trading-evidence-audit/tree/6b352ee7ebbc44b89d4ec4d189f248cbb1034dc7)

集計コードの再実行、91件の独立再分類、全文引用の再検査、売買バックテストは未実施。本番戦略の採用・実注文・一般公開を決定したものではない。

[比較・確認結果](index.md) / [未実施の実験案](experiments.md)
