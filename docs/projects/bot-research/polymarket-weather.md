---
id: e736f8c3-0e41-4b28-b006-b217540a672c
title: "Polymarket天気市場：データ不足から3都市の追加検証まで"
category: bot-research
tags: ["polymarket", "weather", "backtest", "point-in-time"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-11-20
evidence: mixed
---

# Polymarket天気市場：データ不足から3都市の追加検証まで

## 結論

天気市場は継続研究の候補だが、気象予報を使う追加価値と実運用の収益性は未確認である。2026年10月5日の最新追加研究では、3都市・72都市日・34暦日の64仮想約定で＋35.60954ドル相当だった。一方、過去7日間の気温平均だけを使う対照も＋27.92558で、日付を揃えた差＋7.68396の95%区間は［−5.40544, 21.25928］とゼロを含む。利益の全額を予報の情報価値とはみなせない。[10月5日の追加研究](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/research/WEATHER_DEEP_REPORT.md)

確認日は2026年11月11日。以下は固定commitの報告を整理したもので、今回データ取得・バックテスト・実注文は実行していない。

## 初期研究のデータ不足

`weather-polymarket-research` はNew YorkのLaGuardia空港（KLGA）を対象に、GEFS予報・観測・市場ルール・価格を、その時点で利用可能な情報だけで結ぶ研究だった。初回報告は予報メンバー未整備を記録し、後続実装では予報を取得したものの観測期間と揃わなかった。保存された最終summaryも `insufficient_data`・0取引である。損益欄の0は、戦略の成績を測れたという意味ではない。履歴価格もLevel 1の価格代理と、実askが必要なLevel 2を区別している。[初期・継続報告](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/weather-polymarket-research/reports/research_findings.md)、[保存summary](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/weather-polymarket-research/results/backtest_summary.json)、[README](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/weather-polymarket-research/README.md)

## Chicagoでの追試と判断の更新

後の `polymarket-strategy-lab` はChicago KORDを対象に、2026年8月1〜30日だけでGFS・ECMWF予報を校正し、8月31日〜9月29日の30日を評価した。約定履歴を価格代理にした初回は20試行・1仮想約定で−0.20960ドル相当。次に全330市場・660のYes/No tokenの板を復元すると、鮮度60秒以内・5株・60秒の執行遅延・1株1セントの不利な価格差で、28試行・27仮想約定・＋17.95562となった。同じ期間の結果を見た後の探索的追試であり、未使用期間の確証ではない。初期資金1,000に対して＋1.795562%、30日損益の95%区間は［−1.04438, 37.36698］だった。[最終報告](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/REPORT.md)、[損益の独立監査](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/research/weather-full-review.md)

鮮度5秒へ厳しくすると9仮想約定・−2.13668になった。ただし10月5日の分解では、元の27約定のうち5秒を満たす6件は＋2.23560、新しく選ばれた3件が−4.37228だった。結果の反転には取引対象の変更も含まれ、「元の利益すべてが古い板に依存した」とは言えない。[追加研究の再分析](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/research/WEATHER_DEEP_REPORT.md)

## 3都市への追加検証

主要条件を保った新しい標本の内訳は次のとおり。前のChicago30日分は、この合算へ重ねていない。

| 地点 | 評価期間 | 仮想約定数 | 純損益 |
|---|---|---:|---:|
| Chicago KORD | 2026年9月30日〜10月3日 | 3 | −0.33140ドル相当 |
| NYC KLGA | 2026年8月31日〜10月3日 | 32 | ＋15.78206ドル相当 |
| Atlanta KATL | 2026年8月31日〜10月3日 | 29 | ＋20.15888ドル相当 |

合算は各都市1,000、合計3,000の初期資金に対して＋1.186985%。34暦日の都市別損益を日付ごとにまとめ、3日ブロックで再標本化した合算95%区間は［1.38324, 67.96112］だったが、都市別区間はすべてゼロを含む。72都市日を独立した72標本とは扱わない。64約定のうち51件がNoで純利益の約88%を占め、選択取引の平均予報勝率62.71%に対し実勝率は50.00%だった。対照モデルとの比較は主結果を見た後の探索的評価である。[追加研究の結果・統計・対照](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/research/WEATHER_DEEP_REPORT.md)

観測済み最高気温が区間上限を超えた場合のNo買いは、別戦略として保留する。Chicago後半の390時点・4,290の市場と時刻の組合せでは温度条件を満たす1,248件があったが、取引履歴の疎さと高いNo価格で取引に至らなかった。午前10時の実板による補助診断でも条件該当39市場にNoのask数量はなく、全13時刻を調べた結論ではない。[戦略別の診断](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/REPORT.md)

## 仮説・未検証事項と再開条件

予報runの6時間後に利用可能という時刻、静かな板の接続継続、表示された5株を買えることは仮定を含む。IEM観測と公式決着の不一致もあり、決着元の変更は日別に保持されている。保存部分データのhash検査と、配布元の全原本のhash検査は別で、最新追加研究の全原本hash照合は未実施。調査当時の手数料を過去へ適用した評価で、現在の仕様や当時の注文受理を検証したものではない。[追加研究の限界](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/research/WEATHER_DEEP_REPORT.md)、[板復元の監査](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/research/weather-full-book-review.md)

元資料の再開案は、条件を固定した将来の無注文観測で、予報の実到着時刻、tick・最小数量、接続継続、判断時と遅延後の板、7日平均との差を記録すること。5株超の容量や通年・他国への一般化も未確認である。これは元資料に記録された判断で、ユーザーの運用承認ではない。ユーザーの決定として確認できるのは、今回のprivate wikiへの取込指示だけである。

[調査全体の案内](index.md)
