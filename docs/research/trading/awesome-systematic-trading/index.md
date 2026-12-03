---
id: e3275252-4a6f-4eed-9ece-afe0d8ebddae
title: "Awesome Systematic Trading：戦略論文とバックテストツールの探し方"
category: research
tags: ["trading", "backtest", "systematic-trading", "python"]
status: approved
visibility: public
created: 2026-12-03
updated: 2026-12-03
evidence: mixed
---

# Awesome Systematic Trading：戦略論文とバックテストツールの探し方

Papers With Backtestがまとめた、ルールに基づく売買の研究に使える資料集。日本語READMEから、資産別の戦略、Pythonライブラリ、データソース、書籍・動画・講座を探せる。戦略のコードやデータを複製して試す入口は、リンク先のPapers With Backtestサービスにある。[日本語README](https://github.com/paperswithbacktest/awesome-systematic-trading/blob/main/README_ja.md)

## 調べたいことから引く

| 調べたいこと | READMEで見る場所 | 掲載例 |
| --- | --- | --- |
| 比較実験の基準となる売買ルールを選ぶ | 「戦略」の資産別一覧 | 株式のバリュー・サイズ効果、商品モメンタム、ビットコインの季節性・トレンド・平均回帰 |
| Pythonで検証環境を選ぶ | 「ライブラリとパッケージ」のバックテスト分類 | 注文や約定を順に扱うbacktrader、配列演算で多数の条件を比較するvectorbt |
| 暗号資産向けの実装を探す | 「トレーディングボット」「データソース」 | Freqtradeのバックテストや資金管理機能、暗号資産向けデータ取得ツール |

## Hyperliquidの戦略研究に使う例

ビットコインのトレンド戦略をLLM戦略の比較対象にするなら、まず原論文でシグナルの計算時刻、売買時刻、対象商品を確認する。同じ期間・約定条件で比較し、無期限先物へ移すときは売買手数料、スリッページ、資金調達料を計上する。こうすると、ルール選択による差と、現物・先物の条件差を切り分けやすい。これは検証案で、掲載戦略の収益性や各ツールのHyperliquid対応は未検証。

## 再現成績を読むときの注意

READMEでは、運営者が論文4,843本をコード化して各戦略の全期間で検証した結果、シャープレシオの中央値は0.37だったと報告している。この値は収録対象の集計であり、特定戦略の未使用期間や実取引での成績を表すものではない。個別のコード・データとこの集計の独立再現は未実施。[日本語READMEの集計と方法への案内](https://github.com/paperswithbacktest/awesome-systematic-trading/blob/main/README_ja.md)

確認日：2026-12-03。[リポジトリ](https://github.com/paperswithbacktest/awesome-systematic-trading)・[トレードの資料一覧](../index.md)
