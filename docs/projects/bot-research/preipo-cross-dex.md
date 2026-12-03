---
id: 89fda298-9ad4-4ea6-8358-f7305ee785f7
title: "Pre-IPO市場：持続する価格差は即時裁定とは限らない"
category: bot-research
tags: ["preipo", "arbitrage", "aster", "lighter", "market-structure"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-11-20
evidence: mixed
---

# Pre-IPO市場：持続する価格差は即時裁定とは限らない

## 結論

2026-10-31の研究は、OpenAIのAster USDT買い/Lighter売りを主対象に、契約単位・価格差・板・Funding・出口を比較した。単位換算後にも価格差は残るが、収束と契約条件に依存する相対価値取引であり、即時に利益を確定できる裁定とは確認されていない。[元研究の案内](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/research/preipo-cross-dex-20261031/README.md)

Wiki確認日：2026-11-11。原資料は研究担当から受領した集計結果をまとめたMarkdownで、元データは転送失敗により元研究のPCに未保存・計算未再現となっている。このWikiでも元データを取得していない。以下の「確定した事実」は、その制約を含む記録の存在を指す。[証拠と保存状態](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/research/preipo-cross-dex-20261031/LIMITATIONS.md)

## 確定した事実

OpenAIのLighterプレミアム2%以上は、2026-09-09 11:00〜10-31 05:00 UTCの1時間足1,243標本で連続したと報告されている。両市場に約定がある366時間でも中央値は+5.664%。ゼロ出来高の持越し足と約定足を分け、価格に合わせた倍率調整や平均差除去はしていない。ただしMarkや時間足は、その値で売買できる証拠にならない。[集計結果](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/research/preipo-cross-dex-20261031/SUMMARY_JA.md)、[計算方法](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/research/preipo-cross-dex-20261031/METHODS.md)

同日06:35:59〜06:36:59 UTCの板3標本では、OpenAIの入口差が+4.32〜4.35%あっても、直後に4脚を反対売買すると手数料込みで赤字だった。

| Aster側買い予算 | 即時往復の計算損益率 |
| --- | ---: |
| 100 USD | −0.67〜−0.69% |
| 1,000 USD | −0.78〜−0.80% |
| 5,000 USD | −1.02〜−1.03% |

率の分母は片側Aster買い基準で、両市場の証拠金合計ではない。基本料率はAster taker 1.25bps、Lighterのmetadata上0を使用し、実口座の条件は未確認。板取得の応答窓は3.90〜11.17秒で、同時約定や注文受付は試していない。[板と費用の条件](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/research/preipo-cross-dex-20261031/SUMMARY_JA.md)

## 元資料に記録された判断と推測

10億株という表示スケールが揃っても、Lighterの総株数仮定とAsterの希薄化後参照株数仮定は同一の権利を保証しない。株式クラス、最終換算倍率、IPO時の数量・取得価調整、先行精算が残る。流動性の非対称や内部価格機構は乖離の説明候補だが、価格差の原因を識別した結果ではない。[契約と価格形成](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/research/preipo-cross-dex-20261031/CONTRACTS.md)

鞘の全縮小を仮定したOpenAI 1,000 USDの出口シナリオは+38.74 USD、鞘不変では−7.76 USD。中値平均と現在の方向別売買摩擦を固定し、Fundingを除いた感度計算で、予測ではない。30日Fundingも履歴項目の定義が未確定な条件付き率比較にとどまり、検証済みの保有収益とは扱わない。[出口とFunding](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/research/preipo-cross-dex-20261031/SUMMARY_JA.md)

同日12:52〜12:55 UTCの追加132条件ではAnthropicのAster USD1買い/Lighter売りが条件付きで残った。一方、Oura54条件とAster内USDT/USD1の36条件はすべて入口差が負。FXイベント時刻が約794〜1,000秒古く、Funding・交換・ヘッジ・借入費用も除外されており、無条件の実行候補へ昇格した組合せはない。[追加候補](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/research/preipo-cross-dex-20261031/ADDITIONAL_CANDIDATES.md)

## ユーザーの決定

今回の指示はPrivate Wikiへの整理。銘柄や取引経路の採用、ポジション構築、資料取得の再試行を決定したものではない。

## 未検証と再開条件

第一に元データを正式な方法で受領し、提供元ハッシュとの照合・安全な展開・集計再現を完了する。期待ハッシュが文書にあるだけでは照合済みにならない。元研究はWindowsの属性保存機能不足で正式保存が停止したと記録しており、このWiki取込では再転送していない。

次に契約同一性とIPO処理、Fundingの符号・時刻・精算価格、実口座の手数料と注文制限を確認する。鮮度を揃えた板とFX、部分約定・片脚未約定・清算・ADL・将来の出口深度を含む評価が必要。過去のMark損益や価格差の持続を、そのまま実現利益や将来勝率へ読み替えない。[未検証事項一覧](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/research/preipo-cross-dex-20261031/LIMITATIONS.md)

## 関連記事

- [JPYC裁定とLP：出口と資金回転を分けて評価する](jpyc-arbitrage/index.md)
- [調査全体の案内](index.md)
