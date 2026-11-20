---
id: 75620d94-f345-455e-88e5-f1978ca20a6e
title: "決済方策比較：固定の買付条件でMLP・強化学習を評価する"
category: bot-research
tags: ["btc", "eth", "exit-policy", "reinforcement-learning", "backtest"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-11-20
evidence: mixed
---

# 決済方策の比較

**買う時刻を全方式で固定した比較では、MLPを強化学習で追加学習しても改善や統計的優位は確認されなかった。** 元論文はSPXオプションの決済を扱うが、ここではBTC/ETHの現物相当の買いと現金に置き換えている。オプション戦略や原論文の性能を再現した結果ではない。[研究の範囲](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/exit-policy-research/README.md)

## 原資料で確認した条件と結果

資料確認日2026-11-11。[SwingGuard](swingguard.md)と共通のBTC/ETHデータを使用し、7日分の準備期間後を時系列順に60/20/20で分割。最大保有の終端まで同じ区間に収まる取引だけを使う。各銘柄に初期資産100,000 USDTの半分を割り当て、49時間ごとに買付、最大48時間保有、早期決済後は次の買付まで現金で待つ。全方式に損切り4%・利確8%、片道手数料10bp・スリッページ5bpを適用する。[固定条件と情報分離](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/exit-policy-research/README.md)

| 決済方策 | 通常条件のテスト純収益 | seed間の標準偏差 |
| --- | ---: | ---: |
| 12時間で決済 | −17.642% | 0 |
| 共通の保護注文の下で最大48時間保有 | +11.956% | 0 |
| MLP | −9.191% | 5.712ポイント |
| MLPから追加学習したActor–Critic | −9.317% | 5.705ポイント |
| 最初から学習したActor–Critic | −10.771% | 4.326ポイント |

学習方式は各5seed平均。全seedが同じ価格経路を共有しており、独立した5つの市場実験ではない。MLPから追加学習した方式には事前学習と教師への制約も加わるため、差を初期重みだけの効果とは呼べない。[修正後の結果表](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/exit-policy-research/reports/report_ja.md)

RL側の予算は両方式とも100更新×16episodeだが、早期決済によって有効な判断数は異なる。原典の1,000更新より小さいCPU試行であり、学習不足や予算を変えた場合の結論までは検証していない。[学習予算](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/exit-policy-research/README.md)

## 境界処理の修正から残す知見

48時間満了の始値が利確水準を飛び越える場合、旧実装は有利な始値で売却していた。修正後は既存の損切り・利確を先に適用し、利確は指値相当の水準、下方への飛び越えは不利な始値で処理する。満了足の後続の高値・安値は見ない。

この不具合は合成例では結果を変えたが、保存済みの全406episode×3条件には該当経路がなく、指標への影響は0だった。15モデルを再学習せず全100runを再評価し、8,000取引・2,413,475資産行を照合したという記録がある。**不具合が存在することと、過去の数値に影響したことを分けて記録する**事例になる。[境界修正と影響監査](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/exit-policy-research/reports/report_ja.md)

## 仮説・未検証と再開条件

学習方式が劣った理由を一つに特定する証拠はない。結果は固定した買付時刻・費用・保有期間に依存する。新しい市場期間、別の買付条件、時間順の再学習で確認する必要がある。新規checkoutには元モデルの重みや全台帳が含まれず、公開コードからの新規学習が旧重みと完全一致する保証もない。今回の取込では学習・再評価を行っていない。[成果物と限界](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/exit-policy-research/README.md)

## ユーザーの決定

Wikiへの取込のみ。学習方式や最大48時間の固定決済を実運用へ採用する判断は未定。

[調査全体の案内](index.md) / [因子探索と選択バイアス](evoquantlab.md)
