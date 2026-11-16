---
id: 74881126-ed22-4ca8-bae9-99c55854436a
title: "予測モデル・金融データ・分析画面の比較"
category: research
tags: ["trading", "ai", "github"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-13
evidence: mixed
---

# 予測モデル・金融データ・分析画面の比較

確認日：2026年11月13日。いずれもREADMEの説明を照合した段階で、学習・推論・バックテスト・サービス起動は未実行。

## Kronos

[shiyu-coder/Kronos のREADME](https://github.com/shiyu-coder/Kronos/blob/67b630e67f6a18c9e9be918d9b4337c960db1e9a/README.md)

OHLCVなどのローソク足系列を扱う金融基盤モデル。45以上の取引所由来のデータを用いた学習と説明されている。これは著者側の説明であり、学習データ全体を監査したわけではない。

予測系列が出ることと、コスト控除後の取引利益は別。評価には学習期間との重複、未見期間・市場、売買規則、手数料等をそろえる必要がある。元投稿の「4月以降コード変更なし」という記述は履歴を独立調査しておらず、現状として採用しない。リンク先論文も今回の精読対象外。

## OpenBB

[openbq-org/OpenBB のREADME](https://github.com/openbq-org/OpenBB/blob/e43353a82815ff9ba56ad1b7ad47c32729dcf314/README.md)

金融データをPython、分析画面、APIなどから扱うための基盤。戦略そのものというより、異なる情報を取得・統合する層に位置する。

データ源ごとの契約・更新頻度・欠損・改訂、調整後価格などの定義が下流の分析へ影響する。ツールが同じでも入力条件が違えば比較結果は変わる。データ提供条件は今回個別確認していない。

## daily_stock_analysis

[ZhuLinsen/daily_stock_analysis のREADME](https://github.com/ZhuLinsen/daily_stock_analysis/blob/86d5d1c16f9df46b67dac2a4a17e788ad1bb7e2e/README.md)

複数市場の株式情報をLLMで整理し、分析ダッシュボードや通知にまとめる用途。読むべき情報を集約する道具と、検証済み売買システムを区別する。

レポートの読みやすさは予測性能を意味しない。引用元との整合、情報の時点、銘柄・市場の取り違えを点検する必要がある。通知サービスへの設定や送信は行っていない。

## tick-stock-panel

[shy3130/tick-stock-panel のREADME](https://github.com/shy3130/tick-stock-panel/blob/f9cb383c5918c6a88a412f3ce43d59fe81b94ccc/README.md)

中国A株向けの研究・監視ワークベンチ。戦略、バックテスト、因子、分析画面などを扱う。READMEは取引コストや市場制度を考慮する旨を記載している。

中国A株の取引制度・データを前提とする説明を、暗号資産の24時間市場へ直接適用しない。検証済み収益を確認したわけではなく、既存Hyperliquid研究への互換性も未確認。

## 選択の軸（提案）

未来系列の研究ならKronos、データ取得の整理ならOpenBB、日次レポートならdaily_stock_analysis、中国A株の研究画面ならtick-stock-panel、という役割で分ける。人気順位ではなく、対象市場と作業上の不足に合うかを先に見る。

[一覧へ戻る](index.md)
