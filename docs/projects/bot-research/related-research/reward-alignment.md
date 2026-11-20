---
id: 5170aa21-e62e-4196-891b-56efb97e6413
title: "Reward Alignment：報酬の意図と方策を照合する"
category: research
tags: ["bot-research", "rl", "reward", "validation"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# Reward Alignment：報酬の意図と方策を照合する

「意図したリスク選好を方策が実装したか」と「運用で利益が出たか」を分ける研究。前者の改善を、そのまま後者の保証には使わない。再計算は2026-10-31、保存結果の再点検は2026-11-13。

## 原論文で確認した事項

継続価値を含むactor–criticは近視眼的報酬に比べ、方策距離と一段階逸脱利得を減らした。一方、432か月の米国業種ポートフォリオでは、報酬を理論目標に整合させても実現成績の改善を示さなかった。理論上の整合性と市場の予測可能性は別の評価になる。

## この作業の独自検証

公式commit `9e5b2aa`の保存済みneural方策1,620件、PPO方策40件を再評価し、次の値を再計算した。

| 指標 | 再計算した低下率 |
| --- | ---: |
| actor–criticの方策距離 | 59.1501% |
| 一段階逸脱利得 | 81.4270% |
| PPOの方策距離 | 33.3037% |

保存値との差は最大9.87×10⁻¹⁴、検査した証明上界の違反は0件。公式の出力検査も通過した。これは保存方策の再評価で、全seedの再学習ではない。

Binance BTCUSDTの2026年1〜9月には、別の表形式RLで応用実験を行った。費用と分散罰則を含む係数10は純収益＋0.21%、最大DD5.03%だったが、スリッページを片道1bpから5bpへ増やすと−1.05%。活動は2か月だけで、収益優位性は確認できなかった。

## 推論による応用

価格損益、手数料、Funding、リスク罰則を別記録し、尺度を変えたとき建玉・売買頻度・見送り率がどう変わるか監査する。低DDが意図した制御によるものか、ほぼ取引しなかったためかを分ける用途に向く。

## 未検証・制約

432か月分析の全再計算と、Binance上での著者actor–critic／PPOの再現は未実施。独自RLにはDD・清算接近罰則を入れていない。11月13日に旧シミュレーターの価格ギャップ時の清算見逃しも判明し、旧結果の「清算0件」は安全性の根拠に使えない。

## ユーザーの決定

Private Wikiへの研究整理とmainへの反映。戦略の本番採用・実注文は決定していない。

## 出典・関連記事

- [原論文v2](https://arxiv.org/html/2610.34153v2)
- [公式実装・再計算対象commit](https://github.com/DataismLab/Reward-alignment/tree/9e5b2aaf14123e8f960fd304e46bfefa519dafac)
- [再計算と独自Binance実験](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_validation_20261031/REPORT.md)
- [清算判定の制約訂正](https://github.com/caprice1026-disc/bot_research/blob/6db1f50d2314b522d16dc4e5b46bf065643ff93c/binance-btcusdt-futures-research/paper_review_20261113/RESEARCH_SUMMARY.md)
- [研究一覧](index.md)・[横断比較と検証範囲](comparison.md) — 報酬整合性、収益性、実行安全性の検証を分けて読む。
