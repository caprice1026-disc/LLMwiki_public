---
id: d06d9409-f00b-42f1-a552-6dd94d0f9585
title: "Hyperliquid AI Trader：注文実験と戦略研究の到達点"
category: bot-research
tags: ["hyperliquid", "llm", "risk-management", "backtest"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-12-03
evidence: mixed
---

# Hyperliquid AI Trader：注文実験と戦略研究の到達点

## 結論

この研究から持ち帰れるのは、LLMの提案を固定リスク制限で検証する設計と、単純な短期売買が費用込みで成立しなかった記録である。Testnet用の注文プログラム、オフラインの戦略研究、少数地点のLLM評価を区別して読む。LLMによる収益性やMainnet運用を実証した資料ではない。

確認日は2026-11-11、対象は `bot_research` のcommit `9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f`。以下の確認済み事項は、この版の資料に記録があるという意味であり、今回のWiki取込では注文・API呼出・バックテストを再実行していない。[元README](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/hyperliquid-ai-trader/README.md)

## 何を調べたか

Testnet botは、Geminiが方向とSL・TPを提案し、Pythonの固定Risk Engineが検証して注文する構成。LLMには銘柄、数量、レバレッジ、ネットワーク、walletを選ばせない。自動Function Callingを無効にし、検証した単一の提案だけを実行する。Mainnet設定は起動時に拒否する設計である。[注文経路と安全境界](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/hyperliquid-ai-trader/README.md)

オフライン研究は別の台帳・設定・promptを使う。確定1分足だけから特徴量を作り、Entry遅延、最長300秒保有、SL・TP、手数料、spread、slippage、Fundingを扱う。同じ足でSLとTPに届いた場合は、主結果をSL先、感度分析をTP先として曖昧さを残す。見送り時の参考結果 `shadow` は口座へ加算しない。[研究v3の範囲](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/hyperliquid-ai-trader/README.md)

## 確認できた結果

初期戦略の根拠資料では、2025-09-01〜2026-08-31 UTCのBinance USD-M BTCUSDT 1分足とFundingを使い、LLMなしで5分momentumとmean reversionを比較している。固定1秒遅延・300秒保有・費用・Risk制限の下で、連続口座は両方とも最大DD25%で新規取引を停止した。

| 固定ルール | 完了取引数 | 費用込み損益 |
| --- | ---: | ---: |
| momentum | 749 | 約-250.2257 USD |
| mean reversion | 796 | 約-249.6711 USD |

独立した12か月の再生も全月が同じDD上限へ到達したが、各月は別口座であり年間資産曲線として合算しない。末尾の価格不足は `partial` のまま残す。これはBinance入力の結果で、Hyperliquidの成績でもLLMの成績でもない。[初期戦略の由来](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/hyperliquid-ai-trader/configs/research/initial_strategy_provenance.md)

条件を絞った追試も採用には至らなかった。2026-09-15の記録では、同じ1年間から境界256ラベルを除いた1,681,664件が完結し、探索で選んだD候補4種（Q75 gate、5・10・15・30分、固定SL・TP）がすべて連続口座の約25%DD上限へ到達した。元資料の結論は `partial` かつ `inconclusive`。v002を作らず、v001と空のactive rulesを維持している。[条件付き初期戦略研究](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/hyperliquid-ai-trader/README.md)

## 元資料の判断と仮説

学べる設計上の要点は、提案・検証・執行を分け、収益が出ない結果や未完了状態を保存することにある。一方、「LLMが条件選別を改善できる」は未検証の仮説として扱う。

50地点のGemini Batch pilotは、モデル・token上限・最大0.35 USDの予約上限を固定した小規模評価の経路として説明されている。この設定やCLIの存在だけから完了済みの成績を推定しない。地点別評価は無作為な点集合であり、連続売買の資産曲線にもできない。[pilotと地点別評価の制約](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/hyperliquid-ai-trader/README.md)

今回のユーザー決定はprivate wikiへの知識化である。元資料の戦略維持判断は、その研究時点の記録として保存し、今回の採用承認とは扱わない。

## 未検証と再開条件

まずGit管理外の入力、manifest、研究台帳、評価出力を確保し、保存hashと突き合わせる必要がある。料金・モデルの利用可否・口座条件は当時のREADMEをそのまま現行値として使わず、実験再開時に確認する。今回、元データの復元と収益の独立再計算は未実施。

収益性を再評価する場合は、同じ市場・同じ費用・同じリスク条件の対照群を固定し、未使用期間と将来shadowで比較する。Testnetは注文、部分約定、保護注文、再送、口座照合の機能確認に用い、収益性の採否と分けて記録する。継続保有や追加・縮小を調べる場合は、別研究の[LLMポジション管理](llm-position-management.md)を参照する。

## 米株無期限先物の薄商いを警戒する時間帯

2026-12-03確認。Trade.xyzなどで米国上場株・株価指数の無期限先物を取引するときは、米株の引け前後、CME株価指数先物の休止中、週末に成行注文の滑りを警戒する。通常営業日の目安は次のとおり。時刻は米東部時間を基準とし、祝日・短縮日は各市場の日程を確認する。

| 場面 | 米東部時間 | 日本時間（米国冬時間） | 日本時間（米国夏時間） |
| --- | --- | --- | --- |
| 米株の引け前後（前後15分を観察） | 15:45–16:15 | 翌05:45–06:15 | 翌04:45–05:15 |
| CMEのNQ・ESが平日に定例休止 | 17:00–18:00 | 翌07:00–08:00 | 翌06:00–07:00 |
| CMEの週末休場 | 金17:00〜日18:00 | 土07:00〜月08:00 | 土06:00〜月07:00 |

**市場で確認できること。** 平日のCME休止中もNasdaqの現物時間外取引は20:00 ETまで続く。指数先物によるヘッジは一時停止するが、個別株の気配は引き続き参照できる。週明けはCME再開と個別株の夜間取引開始がずれる。Blue Ocean ATSの通常開始は日曜20:00 ET（月曜の日本時間で冬10時、夏9時）。[CMEの指数先物取引時間](https://www.cmegroup.com/markets/equities/sp-500-and-nasdaq-100-futures.html)・[Nasdaqの現物取引時間](https://www.nasdaq.com/market-activity)・[Blue Ocean ATSの取引時間](https://blueocean-tech.io/faq/)

**注文前の確認。** 現物の最終約定時刻と現在の気配を確認する。先物を買って現物でヘッジする場合は、先物の売り板と現物の買い板を予定数量まで照合する。週末の乖離は現物が先物に追いついて解消する場合もある。Hyperliquidの清算と標準TP/SLの発火はマーク価格を参照するため、約定足のヒゲだけで清算の発生を判断しない。[Hyperliquidの価格指標](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/robust-price-indices)

**未検証。** [調査のきっかけとなった投稿](https://x.com/BidaoOfficial/status/2127901647107948901)の板の減少率、反転率、意図的なストップ狩りという解釈は独立再現していない。警戒帯は執行条件を見直す目安とし、再開時刻だけを根拠に逆張りしたり、損切りを遅らせたりするルールは導かない。

## 出典と関連記事

主要出典は本文中の固定commitリンク。元README末尾には共通基盤移設を「未実施」とする古い案内も残るため、後続の位置管理・STGの到達点は各資料で個別に確認する。

[調査全体の案内](index.md)
