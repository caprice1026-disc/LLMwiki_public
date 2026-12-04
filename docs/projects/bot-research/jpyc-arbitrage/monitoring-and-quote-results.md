---
id: 16eba58a-0653-4396-b7a0-2c75ed038a64
title: "JPYCの価格監視とPolygon・Avalancheの検証状況"
category: bot-research
tags: ["jpyc", "arbitrage", "uniswap", "polygon", "avalanche", "fx"]
status: approved
visibility: public
created: 2026-12-04
updated: 2026-12-04
evidence: mixed
---

# JPYCの価格監視とPolygon・Avalancheの検証状況

確認日：2026-12-04（日本時間）。価格監視、数量別見積もり、過去のシミュレーションは別の結果として扱う。**指定されたPolygonプールの今回の見積もりでは、参考為替で円換算すると、費用を追加する前から1円償還の額面を上回った。実売買・送金・償還は行っていない。**

## 価格監視：集計価格は買い付け可能な価格ではない

CoinGeckoの現行JPYC（IDは `jpycoin`）の円建て観測を毎時取得し、同じ銘柄ID・観測時刻の重複を除いて記録している。2026-12-04 22:15 JSTの確認時点で11,027行。2026-11-05 04:13頃から11-15 16:25頃までの約10.5日分は欠損し、補間していない。旧前払式の `jpy-coin` や旧版の `jpyc` は同じティッカー表示でも別データとして扱う。DEXと突き合わせる場合はチェーンIDとトークンアドレスを照合する。[CoinGeckoの現行JPYC](https://www.coingecko.com/en/coins/jpycoin)・[時系列API仕様](https://docs.coingecko.com/reference/coins-id-market-chart)

## Polygon：2026-12-04の数量別見積もり

[Polygonの指定プール](https://dexscreener.com/polygon/0xfda7E76F768cE8152bbe6E2aCbF5bF16fAf02eB6)は、現行JPYCとnative USDCのUniswap v3、手数料0.30%。チェーンID 137、ファクトリーの対応、USDCの小数6桁とJPYCの18桁を確認した。[ブロック98451754](https://polygonscan.com/block/98451754)（20:18:40 JST）に固定し、[Polygon版QuoterV2](https://developers.uniswap.org/docs/protocols/v3/deployments/v3-polygon-deployments)へ各数量のJPYCを買うために必要なUSDCを読み取り専用で問い合わせた。

| 受け取るJPYC | 必要なUSDC | DEX表示単価との差 | 額面償還の損益分岐（円/USDC） |
| ---: | ---: | ---: | ---: |
| 1 | 0.006237 | +0.32% | 約160.33 |
| 10,000 | 62.371089 | +0.32% | 約160.33 |
| 100,000 | 624.147824 | +0.39% | 約160.22 |
| 1,000,000 | 6,259.015845 | +0.68% | 約159.77 |

比較に使ったDexScreenerの読み取り時の表示は0.006217 USDC/JPYC。同じブロックのプール状態から求めた、手数料を含まない限界価格は約0.0062178164 USDC/JPYCだった。表示価格との差にはプール手数料、数量に応じて平均価格が動く分、丸めが含まれる。プール手数料は見積もりに入っているので二重に引かない。実際の注文、ガス代、執行までの価格変化は含まない。

損益分岐は、受取JPYCを全量1円で償還できると置き、その他費用をゼロとして「償還額 ÷ 必要USDC」で計算した。たとえば1 USDCを161円で調達すると、1万JPYCの買付原価は約10,042円で、償還額1万円をすでに上回る。別時点の[日銀のドル円公表値](https://www.boj.or.jp/en/statistics/market/forex/fxdaily/fxlist/fx261204.pdf#page=1)と[CoinGeckoのUSDC/USD](https://www.coingecko.com/en/coins/usdc)から置いた参考範囲（約160.77〜160.87円/USDC）でも、1万・10万・100万のすべてで買付原価が額面を上回った。これは同時刻の執行可能な為替ではなく、結果が為替の仮定にどれだけ依存するかを見る比較である。

## 過去のPolygon検証とAvalancheの進捗

- **Polygonの過去検証**：2026-10-19〜20の約23時間38分、別のUniswap v4プールで80条件を再生した。元本約15.8万円・1注文1,000 USDCの例で、期間内に償還した分のモデル利益は、即時なら約27,249円、1時間なら約8,434円、24時間なら0円。24時間条件の約509円は期末の未償還分が後日額面で回収された場合の値。期間内の現金化ではない。[償還試算の条件と限界](limitations.md)
- **LP・為替・原子的裁定**：片側LPの限定再生と為替感度分析は実施済み。複数プールを使う往復経路の存在は、手数料控除後の黒字を意味しない。ヘッジや注文順序の効果は収益未実証。[既存研究の整理](index.md)
- **Avalanche**：過去の数量別見積もり1,140件は取得したが、取引・流動性変更の履歴取得が途中で止まった。自己取引後のプール状態と償還待ちを引き継いだ連続再生は未完了で、累積損益は**未算出**。Polygonの結果で代用しない。

## 次に確認すること

まずは実注文を伴わない検証で、数量別見積もりと同時刻の円建てUSDC調達コストを記録する。額面からプール手数料込みの買付原価、ガス、円転・送金費用を引いた残りを比較し、償還待ちで資金を再投入できない時間も分けて集計する。[JPYC EXの償還手順](https://faq.jpyc.co.jp/s/article/jpyc-redeem-how-to)は運用条件の確認先であり、利用資格、上限、入金時刻や受取額を検証済みという意味ではない。

[JPYC裁定とLPに戻る](index.md)
