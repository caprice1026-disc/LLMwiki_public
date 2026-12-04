---
id: d3271192-66ee-49b7-af4c-35d4e123b464
title: "JPYC裁定とLP：出口と資金回転を分けて評価する"
category: bot-research
tags: ["jpyc", "arbitrage", "uniswap", "fx", "simulation"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-12-04
evidence: mixed
---

# JPYC裁定とLP：出口と資金回転を分けて評価する

## 結論

この研究で最も重要なのは出口の区別。同じDEXへ売り戻す場合と、1 JPYCを1円で償還する場合は別の取引である。前者のシミュレーションが赤字でも、後者の条件付き差益は否定されない。一方、償還までの待ち時間と資金拘束を無視すると、元本を何度も使える楽観的な利益になる。[研究概要の固定版（GitHub）](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/jpyc-arbitrage-research/README.md)

過去研究の原資料確認日：2026-11-11。以下の再生結果は固定commitの記録を指す。2026-12-04の確認は別プールの読み取り専用見積もりであり、実売買・償還・過去バックテストの再実行は行っていない。

## 2026-12-04時点の状況

- **価格監視**：現行JPYCの円建て集計価格を毎時収集。11月の欠損は補間していない。
- **Polygon**：指定のUniswap v3プールで数量別の買い見積もりを取得。1万〜100万JPYCでは表示単価より約0.32〜0.68%高く、参考為替での買付原価は1円償還の額面を上回った。下記の10月のv4再生とは別の結果。
- **Avalanche**：過去見積もりは取得したが、連続再生に必要な履歴が不足し、損益は未算出。

[価格監視・数量別見積もり・チェーン別進捗の詳細](monitoring-and-quote-results.md)

## 確定した事実

Polygonの現行JPYC/native USDC、Uniswap v4の1プールを、2026-10-19 20:35〜10-20 20:13:20 JSTの約23時間38分で検証した。285観測点、4注文額、1,140件の過去Quoter見積もりと、120 Swap・29流動性変更が材料である。各時点を独立に見ると、100/1,000 USDCでは全285点に基準ガス控除後の1円参照差益があった。ただし同じ鞘を繰り返し取り出せる証拠ではなく、この利益を合算してはいけない。[独立見積もり（GitHub）](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/jpyc-arbitrage-research/analysis/RESULTS_JA.md)

次の連続再生は、有限の資金と自分の注文による価格変化を次の時点へ引き継いだ。元本1,000 USDC、償還による再投入なし、4段階から最大利益額を選ぶ条件では1回購入し、期末1円評価のUSDC保有比は+478.30円、期末DEX売却では−429.30円となった。評価益と実際に売り戻せる額は一致しない。[資金再利用なしの対照実験（GitHub）](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/jpyc-arbitrage-research/stateful/RESULTS_JA.md)

最新の償還版は同じ期間・同じプールで、初期円元本158,109.01円、1回1,000 USDC、基準ガス、各時点最大1注文を比較した。

| 償還と再投入 | 注文数 | 期間内償還済ロット利益 | 未償還も1円回収する全利益 |
| --- | ---: | ---: | ---: |
| 再投入なし | 1 | +508.82円 | +508.82円 |
| 即時償還 | 202 | +27,248.88円 | +27,248.88円 |
| 1時間待ち | 24 | +8,434.42円 | +9,106.46円 |
| 24時間待ち | 1 | 0円 | +508.82円 |

待ち時間0/1/24時間は感度仮定。調達・送金・償還費用と円/USDCスプレッドはゼロ、ガス用POLは元本と別枠という条件である。24時間待ちの全利益は期末に現金化できていない。[80シナリオで確かめたこと](limitations.md#80シナリオで確かめたこと)

## 元資料に記録された判断と推測

利益源泉の候補は、開始時の割安在庫、JPYCの売り超過、償還・市場間移動の摩擦。実ログでは約1,313万JPYCがプールへ純流入したが、「新規発行したJPYCを売ってDeFiへ入る人の需要」と動機まで確定できない。即時償還ケースは元本を202回転させる条件であり、1回当たり約17%の鞘という意味でもない。[利益源泉の検討（GitHub）](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/jpyc-arbitrage-research/profit_sources/README_JA.md)

追加研究の位置づけも分けておく。

- **為替**：利益計算には既に時点別USDC/JPYが入っている。開始時為替に固定した再実行との差は、実行可能なFXヘッジ利益ではない。[為替感度（GitHub）](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/jpyc-arbitrage-research/fx_impact/README_JA.md)
- **LP**：48条件の限定再生では、片側USDCレンジで割安JPYCを取得し、部分転換で引き出して償還する案を比較した。LP手数料だけを総利益と呼ばず、逆変換・未約定・未収金を含める。[LP比較（GitHub）](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/jpyc-arbitrage-research/lp_strategies/README.md)
- **ヘッジ・hook・バックラン**：構造やコード上の可能性を調べた段階で、収益実証ではない。新しいhookプールへ注文が流れる保証や、売却直後に買える順序保証も未検証。[FXヘッジ（GitHub）](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/jpyc-arbitrage-research/lp_hedge/README_JA.md)、[hook経路（GitHub）](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/jpyc-arbitrage-research/lp_hedge/HOOK_ROUTING.md)、[バックラン設計（GitHub）](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/jpyc-arbitrage-research/lp_hedge/BACKRUN_DESIGN.md)
- **原子的裁定**：同じチェーン内でUSDCへ戻る候補経路の調査で、黒字quoteは未実証。後日の銀行償還はフラッシュローンの同一取引内返済には使えない。旧前払式と現行償還型JPYCも混同しない。[経路候補（GitHub）](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/jpyc-arbitrage-research/atomic_routes/README_JA.md)

## 記録の範囲

過去研究を整理した後、2026-12-04に価格監視と数量別見積もりを含む経過を公開向けに追記した。戦略採用や償還サービスの利用を記録したものではない。

## 未検証と再開条件

実際の償還資格・最低額・上限・営業日・速度、実行可能な円/USDC交換費用を先に確認する。再生は外部注文の入力数量を固定し、競合やLPが自分の注文へ反応しない仮定である。MEV・失敗取引・遅延・approveも未再現。複数日・複数プールで、現金と未償還を分けた前向きPaper観測が必要。[残る限界](limitations.md)では、24時間待ちの例を使って、期間内に受け取った円と未償還のJPYCを分けて読む。

## 関連記事

- [Base LP研究：手数料収入より保有継続との差を見る](../base-lp.md)
- [Pre-IPO市場：持続する価格差は即時裁定とは限らない](../preipo-cross-dex.md)
- [調査全体の案内](../index.md)
