---
id: e3a79473-2485-4fa5-93c6-829381b08670
title: "AIトレーダー6研究の比較とBinance検証：採用できるものと未達事項"
category: bot-research
tags: ["crypto", "llm", "backtest", "risk-management"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# AIトレーダー6研究の比較とBinance検証

**収益戦略として採用できる根拠は得られなかった。運用上の有益性は、変更案を審査する仕組み、約定記録からの復旧、費用と活動率を分ける監査にある。** 確認日2026-11-13。以下は著者の結果と、この研究作業の独自計算を区別して整理したもの。

## 論文で確認したこと

| 研究 | 原論文の結果・確認範囲 | この作業の独自検証 |
| --- | --- | --- |
| [FIDES-Live](fides-live.md) | 注文提案時の評価可能制約で176/281＝62.63%の遵守 | 集計表を照合。原ログは未取得。復旧は別の模擬試験 |
| [Reward Alignment](reward-alignment.md) | リスク選好への方策整合が改善しても、実運用成績は別 | 保存方策1,660件を再計算。全seed再学習ではない |
| [Swarms](trading-agent-swarms.md) | 通信で集中が増えるモデル系列がある | 固定ルールの共通信号実験。LLM通信の再現ではない |
| [Hard to Fool](hard-to-fool.md) | QQQ最終Sharpe0.26、期間別の損益不安定で棄却 | 保存済み22方式へ4条件の事後審査。採用可能な未使用評価ではない |
| [Multi-Pair RL](dynamic-multi-pair-rl.md) | 5seed平均CAGR64.36%、最良seedと基準の検定p＝0.0603 | 表の中央値43.20%、最良seedを除く平均30.59%を再集計 |
| [Wallet Order Flow](wallet-order-flow.md) | 1秒先RidgeのR²が10.88→12.31% | 数値と方法の照合のみ。注文フローを取得・再学習していない |

選外のFinLLM-KGのSharpe2.55→3.15も、費用なしの株式評価である。感情分析actor–criticは、図にtransaction costの記載があるものの、実行できる費用条件・時系列分割・公開実装を確定できなかった。BTCルールへ置き換えて再現成功とはしない。[前週の一次資料照合](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_validation_20261031/REPORT.md)

## 独自のBinance検証

対象はBTCUSDT USD-M無期限先物。入力は2025-10-01〜2026-10-01 UTCの取引価格・mark価格各525,600本とFunding1,095回。OOSは2026年1〜9月の273日、各月の直前3か月で学習した。5分判断、1分遅延、初期資金10,000 USDT、片道手数料5bp＋スリッページ1/3/5bp。注文数量は連続値、板と最小数量は未再現である。

| 独自方式 | 基準費用の純収益 | 最大DD | スリッページ5bp時の純収益 |
| --- | ---: | ---: | ---: |
| 表形式RL・費用＋リスク係数10 | ＋0.21% | 5.03% | −1.05% |
| 日次ルール・共通信号75% | ＋3.64% | 21.56% | −2.52% |
| 上記＋平均ネット目標建玉0.35倍上限 | ＋1.83% | 9.74% | −0.98% |
| 7日モメンタム・日次更新 | ＋1.48% | 25.87% | −5.72% |

これは原論文のactor–critic、PPO、LLM単独、LLM＋RLの再現ではない。日次ルールは初回の結果を見た後の追加検査。RLの＋0.21%は21.32 USDTで、活動月は2月・3月のみ。リスク係数50などのゼロ取引は利益を生む戦略としての成功ではない。[保存結果と詳細](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_validation_20261031/REPORT.md)

11月13日に旧成果物39件のhash一致を確認し、22方式へ「純利益が正」「週クラスタbootstrap下限が正」「高費用でも正」「期間前半・後半とも正」を後付けで適用した。**4条件すべてを通った方式は0。** 既に見た結果への監査なので、通っても新しい最終ホールドアウトにはならない。bootstrapは日次金額損益を初期資金で正規化し、ISO週を10,000回再標本化した下側5%分位。多重比較の補正はない。[再集計コードと条件](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_review_20261113/README.md)

## 運用面の成果と失敗

復旧試験は3故障×100価格の300ケースで、照合方式では重複建玉・保護注文欠落を防げた。対照は無条件再発注であり、事故率や実取引所のcancel/fill競合を測った結果ではない。

一方、旧清算コードには、旧建玉の証拠金不足を新しい目標数量への変更後に判定する不具合がある。2倍ロング、価格100→40、同時にflatという合成反例で、残高が10,000→−2,000となっても清算カウント0だった。診断は `known_failure_reproduced`、終了コード1。**旧結果の清算0件は安全性の根拠から外す。** 旧コードは履歴として保持し、修正済みとはしていない。[失敗の記録](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_review_20261113/results/gap_boundary_audit.json)

## 応用案と再開条件

以下は効果を実証済みの本番変更ではなく、研究からの提案である。

1. 2時間ごとにレビュー案を受け付けても、採用は別に審査する。候補数・期間・費用・最低取引数・比較基準を先に固定し、最終評価不合格なら棄却する。
2. 注文前に旧建玉の維持証拠金を確認する。取引所の注文・約定・保護注文を照合し、復旧が終わるまで新規取引を停止する。
3. 複数モデルの合意とは別に建玉相関と同時決済を監視する。集中制限の効果は単純なサイズ縮小とも比較する。
4. ウォレット情報は受信時刻を記録した執行実験から始める。OHLCVだけで特徴量を代用して再現と呼ばない。

[Hyperliquid AI Trader](../hyperliquid-ai-trader.md)は形式上の提案検証と注文経路を整理しており、収益性の採用審査を追加する際に参照できる。[BTC先物の相場局面](../binance-btc-regimes.md)は分類性能と売買利益を分ける先行例だが、今回とはデータ期間・実験が異なる。

新3論文の全学習・全キャンペーン、同一トークン予算のLLM比較、Hyperliquid実注文、秒単位ウォレット執行、修正後清算エンジンによる歴史再生は未実施。ユーザーの決定は調査・Private Wiki整理・mainへの反映であり、運用採用の承認ではない。

## 出典

正本はbot_researchのcommit `6db1f50d2314b522d16dc4e5b46bf065643ff93c`。[11月13日追補](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_review_20261113/RESEARCH_SUMMARY.md)に確認した論文version・公開実装commit・CSV・診断を固定した。Wiki化の際には市場リプレイを追加実行していない。

[関連研究の案内](index.md) / [bot_research全体](../index.md)
