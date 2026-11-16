---
id: f3f62527-6f85-4320-95b6-e091d80da758
title: "トレード用スキルと話題調査の使い分け"
category: research
tags: ["trading", "ai", "github"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-13
evidence: mixed
---

# トレード用スキルと話題調査の使い分け

確認日：2026年11月13日。README記述の整理であり、スキル実行・注文・外部アカウント接続はしていない。

## day-trader-skill

[Jakeschincariol/day-trader-skill のREADME](https://github.com/Jakeschincariol/day-trader-skill/blob/3d0f4ef6986f4984b7c6bd46f7ff4f87744c3abd/README.md)

日中のチャート、ニュース、計画などを扱う11スキルを紹介している。READMEではペーパー取引を基本とし、実注文には明示承認を求める設計。これは文書上の説明であり、実装監査済みという意味ではない。

「time machine」の10,000回は、過去の日中変動を使う再サンプリングの経路数。別に類似した過去セットアップとの比較も扱うが、10,000件の独立した実取引や未来の再現ではない。標本数、抽出条件、同じデータの使い回しを確認してから確率を読む必要がある。

## trader-skill

[Jakeschincariol/trader-skill のREADME](https://github.com/Jakeschincariol/trader-skill/blob/5189e79b9a480755a3733ac9713f5353981dbe18/README.md)

ポートフォリオ管理、13F開示、議員の取引開示などを調査・計画に使うスキル群。日中売買を中心とする上記とは目的が異なる。ペーパーと人間承認の設計も説明されている。

開示資料はリアルタイム保有や売買理由をそのまま示すものではない。提出遅延、対象範囲、取得価格の違いがあるため、著名投資家の保有を追うだけで同じ結果になるとはいえない。開示日より前に知っていたことにする検証は避ける。

## last30days-skill

[mvanhorn/last30days-skill のREADME](https://github.com/mvanhorn/last30days-skill/blob/b4eb381ad2f93de86fedb3f40118de6a43d0e6e1/README.md)

最近の話題を複数サービスから調べ、反応などをもとに整理する調査ツール。情報源ごとにセットアップ条件が異なる。金融専用の予測器や注文エンジンではない。

取引への利用は「調べる候補を見つける」段階と考えるのが妥当。投稿数や反応数は正確性・独立性・将来リターンの証拠ではない。話題の価格織り込み、宣伝、重複情報も区別する必要がある。これは本調査の評価であり、予測性能を測定した結果ではない。

## 試す場合の評価案

入力時点と出典を記録し、情報収集の時間短縮と売買成績を別の指標にする。まず注文を行わず同じ質問・同じ時点の情報で比較する。口座権限、送信先、注文上限の安全性確認は記事閲覧とは別の作業。

[一覧へ戻る](index.md)
