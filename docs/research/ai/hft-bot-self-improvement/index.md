---
id: d533ec45-004a-417a-8b01-8773e2a60dca
title: "HFT botの自己改善ワークフロー"
category: research
tags: ["ai", "agent", "self-improvement", "hft", "memory", "index"]
status: approved
visibility: public
created: 2026-11-12
updated: 2026-11-20
evidence: mixed
---

# HFT botの自己改善ワークフロー

複数のbotが、実験記録と整理済みの知見を共有しながら改善を続ける事例。注目点は、作業を繰り返す処理と、その結果を整理する処理を分けていることです。

以下は、supermomonga氏が2026-11-11に公開した[X記事](https://x.com/supermomonga/status/2120375864408129846)の要約です。著者の運用報告として整理しており、このWikiでの再現結果ではありません。

## 著者の構成

| 役割 | 使用するもの | 扱う情報 |
| --- | --- | --- |
| 定期実行 | PaseoとClaude Code | botの監視・改善と、知見の整理 |
| データの集約 | 独自のQuantLake、S3、Parquet | Tardis・Databentoの履歴データ、稼働中botの観測・取引記録 |
| bot間の共有 | Obsidian vaultとqmd | 実験記録と、整理された知見 |

データと記録の使い方はAgent Skillsで指示します。

## 改善と整理の二つの周期

| 処理 | 著者の設定 | 保存するもの |
| --- | --- | --- |
| botごとの改善 | Heartbeatで30分ごと。同じセッションを継続 | 仮説・バックテストなどの実験記録であるexperiments |
| botを横断した整理 | Scheduleで6時間ごと。新しいセッションを作成 | experimentsから抽出した知見であるfindings |

各botは他のbotの記録も参照します。実験の蓄積と再利用を、個別リポジトリの外でつなぐ設計です。以上の構成と周期は[原記事](https://x.com/supermomonga/status/2120375864408129846)に基づきます。

## 付録の要点

著者は、実環境で測ったデータ受信・発注・注文イベント受信の遅延や、そのばらつきをバックテストへ反映する方法を挙げています。また、保守予定や異常を確認してbotを停止する作業もHeartbeatに含めています。[原記事の付録](https://x.com/supermomonga/status/2120375864408129846)

## 補足確認と未検証事項

- キャッシュ時間は実行環境の確認が必要です。AnthropicのAPI公式資料では標準は5分で、1時間の設定もあります。記事の60分という認識だけを根拠に、30分間隔なら必ずキャッシュが維持されるとは判断できません。著者のClaude Code環境の設定は未確認です。[Prompt caching](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)
- 取引成績、費用、停止判断の妥当性、この構成による改善効果は独立に検証していません。記事中の画像・関連投稿のグラフも評価対象外です。
- 著者がfindingsとして扱う内容の採用基準や、同時編集の競合を処理する方法は、今回の本文確認では具体化できませんでした。

## 複数botの開発で役立つ場面

botごとに試行錯誤が分散し、別のbotでも同じ失敗を繰り返す場合に、実験履歴を横断して参照する設計が参考になります。改善作業と、その結果を整理する周期を分けることで、各botの開発を続けながら他の実験から次の候補を探せます。

組み合わせる案として、[LLMポジション管理](../../../projects/bot-research/llm-position-management.md)の比較には、stale応答や結果不明の呼出があり、収益比較も未確定という課題があります。この種の運用品質を定期監視の対象にし、問題の再現・修正の検証を改善ループへ渡す設計が考えられます。接続と効果の検証は未実施です。

## 出典と取得記録

| 項目 | 記録 |
| --- | --- |
| 著者 | おもしろフラッシュトレード倉庫（@supermomonga） |
| 原題 | LLM エージェントを活用した高頻度売買システムの自己改善ワークフロー構築 |
| 原URL・投稿ID | [X投稿](https://x.com/supermomonga/status/2120375864408129846) / 2120375864408129846 |
| 公開日 | 2026-11-11。取得ページの公開日時表示による |
| 取得日・状態 | 2026-11-12（JST）。Jina Readerで記事本文・表・付録の取得成功。mdfromxでも本文を照合 |
| 取得経路 | [Jina Reader](https://r.jina.ai/https://x.com/supermomonga/status/2120375864408129846)、[mdfromx](https://mdfromx.com/supermomonga/status/2120375864408129846) |
| 確認範囲 | 本文を要約。mdfromxでは表・コードの欠落があったためJina側を参照。返信は要約対象外 |
| 再現状態 | 未実行。原記事のシステムや取引botは起動していない |

[AIへ戻る](../index.md)
