---
id: ca88ee46-c1cd-4e17-82c0-1221767af6c7
title: "LLMポジション管理：継続保有の検証とクラウド実装の境界"
category: bot-research
tags: ["llm", "position-management", "replay", "trading-core", "staging"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-11-20
evidence: mixed
---

# LLMポジション管理：継続保有の検証とクラウド実装の境界

## 結論

5分ごとに判断しても、建玉は次の判断まで強制決済せず継続保有できる。目標建玉との差分売買、費用計算、永続化と再開は機能検証が進んだ。一方、Geminiの比較は1日・少数取引で運用品質も `partial`。追加・縮小機能やLLMの優位性は結論が出ていない。

確認日は2026-11-11、対象commitは `9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f`。以下は元資料に記録された結果であり、今回のWiki取込でAPI呼出・注文・クラウド接続・履歴再生を実行したものではない。

## 何を調べたか

| 部品・実験 | 実行範囲と到達点 |
| --- | --- |
| `trading-core` | Decimalによる目標建玉との差分、費用計算、単一建玉のシミュレーター。ネットワーク非依存の共通部品 |
| `llm-position-management` | オフラインfixture、Binance実データ再生、予算付きGemini比較。取引所へは発注しない |
| `llm-position-management-stg` | Mainnet公開データで仮想売買するCloud Run・Firestore向け初期実装。別経路にTestnet注文検証CLIがある |

STGのREADMEは、GCP、実Gemini、Firestore、Discord、Hyperliquid接続、Testnet実注文、30日評価を未実施と明記している。接続部品やテストの存在を、稼働済み環境と読み替えない。[共通部品](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/trading-core/README.md)、[位置管理README](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/llm-position-management/README.md)、[STG README](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/llm-position-management-stg/README.md)

## 確認できた結果

最初の実データ機能検証は、2025年9月のBinance BTCUSDT 43,200本とFunding 90件を使う固定script再生だった。初期1,000 USDT、anchor 250 USD、片道手数料0.045%、spread 2 bps、slippage 1 bp、初期SL 2%の条件で、8,640判断・479約定を処理し、費用込み資産増減は-58.074424 USDT。途中再開と連続実行の判断・イベント・最終口座が一致した。これは最適化した戦略でもLLMの成績でもなく、保有・増減・決済・復旧の動作確認である。[実データReplay検証](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/llm-position-management/REAL_REPLAY_VALIDATION.md)

後続の段階では、分足始値と時刻丸めで近似していたFundingを、実際の `fundingTime` とsettlement `markPrice` を保存する経路へ改善した。足内のSLとFundingの前後関係が不明な場合は不利側に評価し、`partial` を残す。旧再生の限界が完全に消えたわけではなく、板約定と足内の厳密な順序は復元できない。[時刻契約の改善](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/llm-position-management/STAGE2_VALIDATION.md)

修正後のGemini比較は2026-09-03 00:00〜翌00:00 UTCの1日。各群1,000 USDT、anchor 250 USD、費用条件を共通化し、応答遅延を実測して受信後の分足で執行した。

| 群 | API判明分控除後PnL | API込み最大DD | 約定数 | 品質 |
| --- | ---: | ---: | ---: | --- |
| no-trade | 0.0000 | 0% | 0 | ok |
| 固定script | +9.6845 | 0.4239% | 16 | ok |
| LLM増減なし | +9.5633 | 0.3786% | 4 | partial |
| LLM増減あり | +4.6599 | 0.1921% | 4 | partial |

金額はUSDT口座にUSDのAPI推定費用を1:1で反映した近似。LLM各群に結果不明の呼出1件があり、最大0.05 USDずつを別途予約している。各群1,440分を処理したが、LLMは長時間待機で12枠を新規呼出せず276判断。stale応答と結果不明が各1件あり、完走と品質の正常性は別である。[比較条件と最終結果](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/llm-position-management/STAGE2_VALIDATION.md)

## 元資料の判断と仮説

LLM増減あり群は小さい新規ロットを選んだものの、保有中の追加・縮小は0回だった。DDの小ささを増減機能の効果とは解釈できない。元資料は `inconclusive` とし、v001採用や本番移行の根拠にしていない。

先行cohortではhold応答のschema不備が見つかり、既存応答を書き換えず、別期間・修正後schemaでやり直した。全先行試行を含むAPI858件のうちusage確定856件、結果不明2件。推定費用2.2572615 USDと不明分予約0.10 USDを共通10 USD上限で管理した記録がある。この金額は実請求の確定額ではない。[不備の保存と費用台帳](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/llm-position-management/STAGE2_VALIDATION.md)

STGには4口座を各500 USDCで30日比較する方針が記録されているが、これは元研究の運用契約であり、実施結果ではない。今回のユーザー決定はprivate wikiへの取込であり、有料実験や配備の再承認を意味しない。[STGの運用契約と未実施範囲](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/llm-position-management-stg/README.md)

## 未検証と再開条件

Git除外の生データ、応答、SQLite、freezeを確保し、hash・費用台帳・群別結果を照合する。モデルの過去相場記憶は排除できず、Binance入力はHyperliquid同venueの検証を代替しない。

元資料の再開順序は、時刻・費用契約と復旧確認、比較条件を固定した履歴検証、同venueの将来shadow、Testnetの注文機能検証である。STGを使う場合はIAM・OIDC・永続化・通知・料金・保護注文の実接続を別々に確認し、30日完走だけで収益性を合格にしない。必要取引件数の統計的基準も未確定である。[再開手順](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/llm-position-management/REAL_REPLAY_VALIDATION.md)、[STGの制約](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/llm-position-management-stg/README.md)

## 出典と関連記事

主要出典は本文中の固定commitリンク。従来の短期保有botとオフライン初期戦略は[Hyperliquid AI Trader](hyperliquid-ai-trader.md)を参照。

[調査全体の案内](index.md)
