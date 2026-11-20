---
id: ce29b50b-a473-4991-8e2f-0ed47e359fc4
title: "自己改善ループ資料"
category: research
tags: ["ai", "agent", "self-improvement", "research", "index"]
status: approved
visibility: public
created: 2026-11-12
updated: 2026-11-20
evidence: mixed
---

# 自己改善ループ資料

AIエージェントによる研究・開発の反復を調べるための資料集です。[WOLF氏の2026-11-11の投稿](https://x.com/FXWOLF2/status/2120379720504352952)で紹介された4資料を、資料ごとに別ページへ整理しました。

## 参考資料

| 資料ページ | 主に読む観点 | 確認した範囲 |
| --- | --- | --- |
| [AlphaTrend：工程を固定したエージェント研究](alphatrend.md) | 研究工程の分割と、結果の評価 | Man Groupの解説本文 |
| [AutoScientist-Quant：予算に応じて探索を変える](autoscientist-quant.md) | 探索方針・共有記憶・評価期間の分離 | 論文v2の方法・評価設計・結果 |
| [R&D-Agent-Quant：因子とモデルを一緒に改善する](rd-agent-quant.md) | 仮説・実装・検証・分析をつなぐ仕組み | 論文v2の構成・実験・限界 |
| [投資戦略構築をAIに任せる方法：成功例と失敗例](uki-hoheto-strategy-agents.md) | AIへ任せる仕事の範囲と、運用上の失敗 | YouTubeの概要欄・章立て・表示字幕 |

## 元投稿の趣旨

WOLF氏は、これらをAIエージェント開発と自己改善ループに役立った資料として紹介しています。また、戦略に加えて開発環境も定期的に見直す運用を提案しています。引用元の投稿では、情報収集から実装・検証まで一度通した工程を、半自動化していく経験を述べています。[紹介投稿](https://x.com/FXWOLF2/status/2120379720504352952)、[引用元の投稿](https://x.com/FXWOLF2/status/2118358070552359262)

## 読み進め方

次は、この資料集での読み順の案です。

1. 動画で、何をAIへ任せるか、成功・失敗を何で判断するかを考える。
2. AlphaTrendで、限られた研究課題を工程に分ける設計を読む。
3. R&D-Agent-Quantで、工程間の入出力と実験履歴のつなぎ方を読む。
4. AutoScientist-Quantで、探索予算と、探索中に見せる評価データの扱いを読む。

## 比較するときの問い

研究開発の自動化を評価するときに、確認したい問いです。

- 何の改善を測るか。作業の完了、実装の正しさ、予測性能、運用結果をそれぞれどう測るか。
- 各試行から何を保存するか。仮説、データの版、コードのcommit、評価条件、費用、失敗理由を後から辿れるか。
- いつ採用・停止・方針変更を決めるか。比較対象と最終評価用データを、反復を始める前に決められるか。

関連する実践例は[HFT botの自己改善ワークフロー](../hft-bot-self-improvement/index.md)を参照してください。

## 取得記録

確認日：2026-11-12。紹介投稿は[Jina Reader](https://r.jina.ai/https://x.com/FXWOLF2/status/2120379720504352952)で取得し、[mdfromx](https://mdfromx.com/FXWOLF2/status/2120379720504352952)と照合しました。各資料の版・確認範囲・未検証事項は個別ページに記録しています。

[AIへ戻る](../index.md)
