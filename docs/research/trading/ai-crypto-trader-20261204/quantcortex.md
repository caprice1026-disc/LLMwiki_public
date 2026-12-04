---
id: 0e9cbf02-64c0-40fb-b86f-831cc4214f65
title: "QuantCortex：売買判断と損益会計を分けるバックテスト監査"
category: research
tags: ["trading", "backtest", "evaluation", "execution"]
status: approved
visibility: public
created: 2026-12-04
updated: 2026-12-04
evidence: mixed
---

# QuantCortex：売買判断と損益会計を分けるバックテスト監査

採用候補は、目標配分の記録を固定し、執行時刻・現金収益・費用の変更が評価に与える影響を切り分ける方法である。暗号資産の収益改善を示す論文ではない。以下は2026-12-04の一次資料確認であり、論文のバックテストやテストコードは再実行していない。

## 著者が報告した結果

評価期間は2018-01-02〜2025-12-31。6本のETFを週次配分する事後監査では、費用控除後CAGRは2.05%、SHVに対するSharpeは−0.04。残余現金の収益をゼロにするとCAGRは0.47%となる。米国セクター9本・国別10本のETFを使う月次比較では、費用を除くと国別のSharpe首位が横断モメンタムから勾配ブースティングへ変わる。これは標本内の順位であり、優位性の検定ではない。[原論文v1・§4、付録B/D](https://arxiv.org/html/2611.39297v1)

月次の勾配ブースティングは5 seedで、各指標をseedごとに計算して平均する。5,000回の循環ブロックbootstrapは21営業日を主条件、5・63日を感度条件とし、既存の収益経路を共通の日付で再標本化する。再学習や探索のやり直しはなく、点ごとの95%区間は多重比較を補正しない。事後監査の戦略試行数も不明で、将来の独立ホールドアウトとは扱えない。[原論文v1・§3、付録A/H](https://arxiv.org/html/2611.39297v1)

## この作業で静的に確認した実装

論文脚注が示す公式実装は `magnaprog/quantcortex`。確認版はcommit `3464ec6556eea507e9bbd9aee486476b4bcc5d24`、committer日時は2026-12-01 10:47:29 UTC。調査途中で見つかった別所有者の同名repoと数値を混在させない。

| 確認点 | 読み取れる仕様と限界 | 固定した根拠 |
|---|---|---|
| 執行時刻 | 終値dから判断し、その後の最初の観測終値eで執行する。新保有が稼ぐのはe以降の区間。次足始値約定ではない | [event engine](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/quantcortex/backtest/engines/event_driven.py#L224-L295) |
| 比較を固定する単位 | 目標配分と価格を固定する。費用が変われば後続NAV・取引数量は変わるため、全注文・全保有数量まで同一とはいえない | [評価契約](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/docs/evaluation-contracts.md) |
| 13bpの分母 | 買付額Bと売却額Sの合計へ `0.0013 × (B + S)` を課す。片道turnoverの `max(B, S)` とは別。NAV比の取引額は売買直前NAV、日次の損益控除率は前日終値NAVを分母にする | [評価契約](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/docs/evaluation-contracts.md#L108-L125)、[成績ガイド](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/PERFORMANCE.md) |
| 現金と価格 | 残余現金にSHVの調整終値リターンを与える。預金利息そのものではない。現金収益ゼロの比較でもSharpeの基準はSHV。ETFの保有数量も調整終値上の会計単位であり、実口座の株数ではない | [成績ガイド](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/PERFORMANCE.md)、[評価契約](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/docs/evaluation-contracts.md#L108-L113) |
| 学習時刻 | 月次の判断時点までに21営業日先のラベルが確定した行だけを学習に使う。一方、予測ラベルの起点は判断終値なので、次終値で始まる保有期間とは一致しない | [学習・特徴量コード](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/quantcortex/research/expansion.py) |
| 注文復旧 | 送信前に意図を保存し、不明な結果の再送を止める。同じ銘柄の別IDでも、先行意図が未解決なら新規送信を止める | [送信処理](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/scripts/paper_trade_cycle.py#L419-L514) |

13bpの内訳は手数料3bp＋固定slippage 10bpであり、板や注文サイズから推定した実測費用ではない。またevent engineは取引間の数量を固定する一方、vectorized engineは目標比率を維持する計算をする。両者の差だけで実装の誤りとは判定できない。[成績ガイド](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/PERFORMANCE.md)

現行ライブラリの成績表示はCAGR2.53%、Sharpe約0.03で、本文の主監査とは異なる。QQQをQQQ自身で回帰した残差の丸め誤差をゼロにする修正が現行表示には入っている。論文は修正前の判断を監査用に保存し、修正の影響を別比較にしているため、両者を同じ戦略結果として扱わない。[公式README](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/README.md#L84-L98)

## 未再現・未検証

原価格行列と実際の配分記録は公開されていない。ハッシュがあっても内容を復元できず、再取得価格には改訂の可能性がある。今回確認したのは公開ソース・文書・テストの記述であり、著者成績の再現成功ではない。[公開範囲](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/README.md#L102-L120)

注文復旧のテストは模擬brokerで、部分約定・不一致応答・snapshot保存失敗などを与える構成だった。コードの存在は、認証付き取引所接続、複数クライアント間の整合性、口座全体の未約定リスク、災害復旧を実証しない。実際のpaper注文も市場注文であり、次足終値のバックテストと同じ約定を保証しない。[模擬テスト](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/tests/test_paper_cycle_prior_reconciliation.py)、[運用上の範囲](https://github.com/magnaprog/quantcortex/blob/3464ec6556eea507e9bbd9aee486476b4bcc5d24/docs/production-readiness.md)

## 推論による応用と今回の範囲

暗号資産では、凍結した売買判断を使い、足の確定・受信・判断・発注・約定の時刻、手数料の分母、Fundingの支払時点を一つずつ変更する監査が候補になる。ただしFunding、証拠金、清算はこのETF評価から検証済みとはいえない。収益予測の有効性とは別に、会計の誤りと復旧時の重複注文を見つける用途として評価する。[比較実験の提案](experiments.md)に条件をまとめる。

今回実施したのは一次資料確認と公開用文書の作成のみ。新たな市場実験、学習、インストール、発注、本番変更は行っていない。

## 出典と関連記事

- [原論文v1](https://arxiv.org/abs/2611.39297v1) — 2026-11-29公開。確認日2026-12-04。NeurIPS 2026 TAEワークショップ論文。
- [公式実装の固定版](https://github.com/magnaprog/quantcortex/tree/3464ec6556eea507e9bbd9aee486476b4bcc5d24) — 静的確認のみ。実験再現・コード実行は未実施。
- [今週の研究一覧](index.md)
