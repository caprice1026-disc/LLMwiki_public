---
id: 8a4f6a3a-9d09-4105-bcbe-20859aac68d7
title: "Base LP研究：手数料収入より保有継続との差を見る"
category: bot-research
tags: ["base", "uniswap", "liquidity", "backtest"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-11-20
evidence: mixed
---

# Base LP研究：手数料収入より保有継続との差を見る

## 結論

Baseの低コストを利用して狭い価格範囲の流動性を頻繁に置き直す戦略を調べた。保存済み結果では手数料収入があっても、同じ初期資産を保有し続けるHODLに劣った。ただし取得できたのは要求した7日間のうち約13.6時間だけであり、戦略全体の採否を決める材料には足りない。[保存済みレポート](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/base-lp-research/results/report.md)

確認日：2026-11-11。以下の「確定した事実」は、固定commitに記録が存在するという意味。このWiki取込では市場データの再取得やバックテストの再実行をしていない。

## 確定した事実

対象はBaseのWETH/USDC、Uniswap v3の手数料率0.05%プール。初期版はAI・強化学習を使わず、過去のSwapを順に再生する。C0は自分の少額LPが過去の価格経路を変えない近似、P0はレンジ内の取引量と流動性シェアから手数料を近似する方式で、個別ポジションの実収益を復元したものではない。[設計書](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/docs/superpowers/specs/2026-08-09-base-uniswap-v3-lp-research-design.md)

長期取得の前に、2026-07-31の1時間を使う動作確認が記録されている。575ログ中511件がSwapで、保存・検証・再生が通った。これは収益性の評価とは分ける。その後の取得はDuneのdatapoint上限で止まり、公式Base RPCへ変更された。[README](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/base-lp-research/README.md)

7日間pilotの要求範囲は2026-06-01〜06-08 UTC。保存済みレポートの取得範囲は06-01 00:00:01〜13:36:31 UTC、Swap 13,182件で、状態は `partial_backtest`。取得済み区間を許可した探索実行では、Threshold Resetに次の結果が記録された。

| 指標 | 記録値 |
| --- | ---: |
| LPの期末評価額 | 4,379.32 USD |
| 同じ初期配分のHODL期末評価額 | 4,969.74 USD |
| HODLとの差 | −590.42 USD |
| 手数料収入 / 費用 | 81.09 / 30.00 USD |
| 純リターン | −10.70% |
| レンジ内時間 / 再配置 | 94.39% / 10回 |

手数料が費用の2.70倍あっても、在庫価値の変化を含む総成績はHODLに及ばない。レンジ内に長くいることや手数料だけを成功指標にすると、この差を見落とす。[数値と取得状態](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/base-lp-research/results/report.md)

## 元資料に記録された判断と推測

元研究は、主指標を手数料APRではなく費用控除後のHODL超過収益とし、9か月未満のデータでは十分な研究結果と扱わない方針を置いた。狭いレンジと高速な再配置が有利かどうかは未確定。今回の短い区間の劣後を、長期でも必ず負けるという一般則に広げない。[評価方針](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/base-lp-research/README.md)

## ユーザーの決定

今回の指示は研究内容をPrivate Wikiへ整理すること。LP戦略の採用、追加データ収集、実資金運用の決定は受けていない。

## 未検証と再開条件

まず取得checkpointを確認し、既存範囲を保持したまま不足区間を補う。保存済みレポートでは `next_block=46765827`、worker停止、parameter sweep未実行となっている。これは固定commit当時の状態で、現在動く収集処理の存在は確認していない。

長期評価には、欠損・順序・重複の確認、十分な期間、未使用期間での検証が必要。履歴receiptによるL2実行費とL1 security fee、在庫交換、価格影響、遅延、MEV等の費用を精査する。現行モデルにはゼロや代理値の費用項目があり、短期の計算成功を実運用費用の検証成功と扱わない。[制約と再開方法](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/base-lp-research/README.md)

## 関連記事

- [JPYC裁定とLP：出口と資金回転を分けて評価する](jpyc-arbitrage/index.md)
- [調査全体の案内](index.md)
