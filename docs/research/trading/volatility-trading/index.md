---
id: 81b4b3f0-5744-4ccd-8a82-acb266595e2f
title: "ボラリティ売買戦略"
category: trading-research
tags: ["volatility", "vix", "risk-premium", "trading", "index"]
status: approved
visibility: public
created: 2026-11-12
updated: 2026-11-20
evidence: mixed
---

# ボラリティ売買戦略

ボラティリティ（価格変動率）への投資を、どの条件で増減・切替するかを調べるテーマです。[かしん氏の2026-11-08の投稿](https://x.com/kashin_moneylab/status/2119440436670738737)と、その参照論文を起点に整理しています。

## 今回の戦略

紹介されているのは、VIXと直近の実現ボラティリティの差を表すeVRPに、VIXとVIX3Mの大小関係を加えた戦略です。二つのシグナルに応じて、ボラティリティの売り・買い・現金へ切り替えます。[著者による解説](https://concretumgroup.com/automating-a-vix-volatility-strategy-with-python-and-interactive-brokers/)

VIXはSPXオプション価格から算出する30日先の予想変動率の指標、VIX3Mは3か月の指標です。これは予想の対象期間の違いであり、VIX指数そのものとVIX先物の商品価格は区別して扱います。[Cboeの期間構造の説明](https://www.cboe.com/tradable-products/vix/term-structure)

## 詳しく読む

- [VIX・VIX3MとeVRPの売買ルール](vix-evrp-dual-signal.md) — シグナル、配分、検証条件、成績、再現前に確認する点

## この資料が役立つ場面

株式中心の運用と違う損益特性を持つ戦略を比較したいときや、売買方向とポジション量の効果を分けて研究したいときの材料になります。著者は株式との混合も検証していますが、実際の商品・執行条件で同じ効果が出るかは別途確認が必要です。[原論文第5節](https://concretumgroup.com/wp-content/uploads/2026/02/The-Volatility-Edge.pdf)

関連する[BTC先物の相場局面分析](../../../projects/bot-research/binance-btc-regimes.md)には、局面を分類できても売買成績の改善につながらなかった結果があります。比較の観点として、局面判定だけでなく、取引対象・方向・配分まで明示したルールを評価する必要性を考えられます。米国株式のVIX指標をBTCへ移した効果は未検証です。

## 確認状況と出典

確認日：2026-11-12。投稿本文は[Jina Reader](https://r.jina.ai/https://x.com/kashin_moneylab/status/2119440436670738737)で取得し、[mdfromx](https://mdfromx.com/kashin_moneylab/status/2119440436670738737)と照合しました。売買条件と成績は著者公開PDFの本文・表を参照しています。投稿の添付画像の読み取りや、バックテストの再実行は行っていません。

対象論文はCarlo Zarattini、Antonio Mele、Andrew Azizによる The Volatility Edge: A Dual Approach For VIX ETNs Trading です。取得版の情報と、参照ページは[詳細記事](vix-evrp-dual-signal.md)に記録しています。

[トレードへ戻る](../index.md)
