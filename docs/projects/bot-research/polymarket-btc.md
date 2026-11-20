---
id: 0f927548-003a-441e-8f1d-ded5c40a5aab
title: "Polymarket BTC 5分市場：計測基盤と3戦略の検証結果"
category: bot-research
tags: ["polymarket", "btc", "backtest", "data-quality"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-11-20
evidence: mixed
---

# Polymarket BTC 5分市場：計測基盤と3戦略の検証結果

## 結論

BTCの5分Up/Down市場では、計測・再生の仕組みは整備されたが、採用できる戦略は確認されていない。元資料の2026年10月4日の判断は、完全セット買いが機会なし、TWAP確率差と終了間際の優勢側追随が後半期間でも損失というものだ。これは固定条件での判断であり、全期間・全市場で利益が不可能だという結論ではない。[拡張評価の独立監査](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/research/btc-expanded-review.md)

確認日は2026年11月11日。以下は固定commitに保存された報告の整理で、今回バックテストや実注文は実行していない。

## 計測から分かったこと

`Polymarket_5m_btc` は、外部BTC市場の変化がPolymarketへ伝わる時間差を調べる収集基盤である。配信元の時刻とローカル受信時刻を分け、市場ID・Up/Down token・価格の種類ごとに系列を区別する。切断をまたぐ反応を除き、判断前の履歴と判断後の評価期間が連続している場合だけ分析する。[収集基盤README](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/Polymarket_5m_btc/README.md)

初期の2時間記録を厳密な5分市場に選別すると、26市場・3,867,260行を残した一方、1,773のチャネル受信gapがあり、26市場すべてが `insufficient_data` だった。大量の行やテスト成功だけでは、連続した分析標本を確保したことにならない。後のレビューでも、古い基準価格の使用や保存失敗時の停止処理を修正している。[計測修復の記録](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/.agent/2026-09-07-polymarket-btc5m-collector.md)、[9月8日レビュー](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/Polymarket_5m_btc/reports/2026-09-08_code_review.md)

## 3戦略の比較

`polymarket-strategy-lab` は別の売買再生評価で、2026年9月1〜30日の毎日16:00〜17:00 UTC、360市場・107,849行へ拡張した。全日24時間の評価ではない。主な判断対象は、初期試行と重ならない9月16〜30日の15日。各戦略の初期資金は1,000ドル相当で、基本条件は1秒の遅延と1株1セントの不利な価格差を含む。[最終報告](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/REPORT.md)

| 戦略 | 後半15日の取引数 | 費用控除後損益 | 読み取り方 |
|---|---:|---:|---|
| Up/Downの完全セット買い | 0 | 計算対象なし | 条件を満たす機会を観測できなかった |
| BTCのTWAP確率差 | 90 | −21.57024ドル相当 | この固定条件は不採用 |
| 終了間際の優勢側追随 | 20 | −5.16474ドル相当 | 損失かつ事前の最低30取引に未達 |

数値は[拡張評価の独立監査](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/research/btc-expanded-review.md)による。完全セットは、鮮度・数量などを満たす64,374行でも両側ask合計の最小値が1.001で、費用を加える前から払戻し1を上回った。0取引を「負けない戦略」とは評価しない。

初期の9月7日約2時間では、修正後のTWAP確率差が9取引・＋1.81109ドル相当だったが、拡張後の損失で採用根拠にならなくなった。TWAP窓を誤った61観測から60観測へ直した後の結果を採用している。また、追随戦略は遅延と価格差を増やすと後半15取引・＋2.47102になったが、通常条件20取引との共通市場は10件だけ。同じ約定へ費用だけを追加すると損失が増えるため、このプラスは費用耐性の証明にはならない。[最終報告](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/REPORT.md)

## 仮説と未検証事項

TWAPの勝率推定や、外部価格とオラクルの差が短時間安定するという前提はモデル仮説である。拡張評価のBinance平均はChainlinkの代理変数で、勝敗は公式winnerを別に用いている。アーカイブ受信時刻は配布側collectorの時刻であり、実際のbotの到着遅延ではない。表示数量、注文の競合、実際の注文受理・約定、保有中の含み損も再現していない。費用は調査当時に確認した仕様を過去価格へ適用したもので、過去の請求額や現在の仕様を保証しない。[モデルのレビュー](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/research/btc-review.md)、[拡張監査の制約](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/polymarket-strategy-lab/research/btc-expanded-review.md)

## 再開条件と判断の所在

再開時は設定を結果を見る前に固定し、別期間・別時間帯で評価する。計測では判断前後の連続coverageと受信gapを確認し、仮想約定では同じ約定への追加費用と、条件変更による銘柄の入れ替わりを分ける。これは上記制約から整理した再検証案で、実施済みの成果ではない。

ユーザーの決定として確認できるのは、今回この研究をprivate wikiへ取り込む指示だけである。戦略の不採用は元資料に記録された判断として保持する。

[調査全体の案内](index.md)
