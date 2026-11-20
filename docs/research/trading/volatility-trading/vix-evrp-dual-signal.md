---
id: 57db0bab-db2c-495d-b9b4-a5ef87744c76
title: "VIX・VIX3MとeVRPの売買ルール"
category: trading-research
tags: ["volatility", "vix", "risk-premium", "backtest", "position-sizing"]
status: approved
visibility: public
created: 2026-11-12
updated: 2026-11-20
evidence: mixed
---

# VIX・VIX3MとeVRPの売買ルール

以下は原論文と著者の実装解説を読み直した記録です。掲載成績は著者のバックテスト結果であり、こちらで再現した結果ではありません。

## シグナルの計算

著者の実装解説では、SPYの日次リターン10個の標準偏差から、予想実現ボラティリティを近似します。VIXと単位をそろえるため、年率・パーセント表示にします。

~~~text
eRV30 = std(直近10個のSPY日次リターン) × sqrt(252) × 100
eVRP = VIX - eRV30
~~~

eRV30は今後の変動率を予測するための近似値です。将来30日間の実現値をシグナルへ入れるものではありません。実装解説は、当日のSPY価格には15:44開始の1分足の終値（15:45 ET時点）を使うとしています。[著者解説第3節、第6節](https://concretumgroup.com/automating-a-vix-volatility-strategy-with-python-and-interactive-brokers/)

## 売買方向と配分

下表は原論文Table 2の戦略3・4を日本語で整理したものです。aはVIXを100で割った配分比率を表します。VIXが20ならaは0.20です。

| eVRP | VIXとVIX3M | 方向 | 固定配分：戦略3 | 動的配分：戦略4 |
| --- | --- | --- | --- | --- |
| 正 | `VIX < VIX3M` | ボラティリティ売り | 20% | a |
| ゼロ以下 | `VIX < VIX3M` | ボラティリティ売り | 10% | 0.5 × a |
| ゼロ以下 | `VIX > VIX3M` | ボラティリティ買い | 20% | a |
| その他 | 上記以外 | 現金 | 0% | 0% |

配分対象は、指数から合成したVIXSHORT・VIXLONGです。VIXSHORTを保有することと、VXXを直接空売りすることは同じ検証ではありません。原論文の単純な比較対象も、VIXSHORTへ20%・残り現金という構成です。[原論文第3節、Table 2](https://concretumgroup.com/wp-content/uploads/2026/02/The-Volatility-Edge.pdf)

著者の後続解説では、売り側をSVXYの買いで実装し、同商品の−0.5倍のエクスポージャーに合わせて投入金額を2倍にする例を示しています。商品の配分率と、狙うエクスポージャーを区別するための例です。[著者解説第4節](https://concretumgroup.com/automating-a-vix-volatility-strategy-with-python-and-interactive-brokers/)

## バックテスト条件と報告成績

原論文の検証期間は2008年1月〜2025年5月。合成商品の年率費用は買い側0.50%、売り側0.80%、売買費用は1回5bpです。15:45 ETにシグナルを計算し、引けのMOC注文で執行する想定で、配分が目標から2パーセントポイントを超えて乖離したときに調整します。[原論文第3節、Table 2](https://concretumgroup.com/wp-content/uploads/2026/02/The-Volatility-Edge.pdf)

| 方式 | 年率複利収益率 | Sharpe | 最大ドローダウン |
| --- | --- | --- | --- |
| 売り側20%を維持 | 6.21% | 0.48 | −32.02% |
| eVRPによる売り・現金切替 | 6.90% | 0.56 | −23.48% |
| 二つのシグナル・固定配分 | 10.47% | 0.87 | −15.16% |
| 二つのシグナル・動的配分 | 16.27% | 1.00 | −31.01% |

出典は[原論文Table 3](https://concretumgroup.com/wp-content/uploads/2026/02/The-Volatility-Edge.pdf)。最終方式の累積収益は+1,271.79%です。動的配分は固定配分より収益率が高い一方、最大ドローダウンも大きくなっています。別に掲載された調整済みドローダウンを、通常の最大ドローダウンへ置き換えて解釈しないようにします。

## 再現前に確認したい点

以下は、資料の照合から残った確認事項と検証上の問いです。

- eVRPがちょうどゼロの場合、Table 2と戦略3は「ゼロ以下」ですが、戦略4の本文の条件枠は「負」と書かれています。上表はTable 2に合わせました。再現コードでは境界の選択を明示する必要があります。
- 実際の商品価格と合成指数で、結果がどの程度違うか。VXXの直接空売りに変えるなら、借株費用や借株可否も別の条件になります。
- 当日の終値を見てから同じ終値で約定させる実装になっていないか。シグナル時刻、夏時間、短縮取引日、注文の受付・約定を確認する必要があります。
- 標準偏差の計算法、価格調整、欠損時の扱いを固定し、期間を延長した検証でも結果が保たれるか。元データの取得、著者コードの監査、追試は未実施です。

[SwingGuard適応](../../../projects/bot-research/swingguard.md)にも、配分の提案と口座リスク制御を分離する設計があります。組み合わせを検討するなら、この戦略の配分案と、口座全体の停止・縮小条件を別々に比較する研究が考えられます。効果は未検証で、BTC/ETHの条件をそのまま流用できるとは限りません。

## 出典と対象版

- [著者公開PDF](https://concretumgroup.com/wp-content/uploads/2026/02/The-Volatility-Edge.pdf)：38ページ。確認日2026-11-12。表紙内の版表示は2025-06-23。参照箇所は第3〜5節、Table 2・3と第6節
- PDFのSHA-256：7058077ac89a94850662da49dd8a7b4d76d3367532ebafa60c1313746b0e3b96
- [SSRN書誌ページ](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5316487)：検索結果では2025-10-28改訂と表示。直接の閲覧は制限されており、今回読んだ著者公開PDFと改訂版の一致は未確認
- [著者の実装解説](https://concretumgroup.com/automating-a-vix-volatility-strategy-with-python-and-interactive-brokers/)：2026-11-12確認。商品への置換、計算時刻、注文手順の説明を参照。紹介コードは実行していない

[ボラリティ売買戦略へ戻る](index.md)
