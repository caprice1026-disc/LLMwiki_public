---
id: 670560cb-4965-4718-8007-79d8074a03b9
title: "Numeraiで上位参加者の手法を読み、自分のモデルを試したい"
category: inbox
tags: ["numerai", "finance", "machine-learning"]
status: approved
visibility: public
created: 2026-12-05
updated: 2026-12-05
evidence: mixed
---

# Numeraiで上位参加者の手法を読み、自分のモデルを試したい

Numeraiは、参加者が提出した株式の予測を組み合わせ、ヘッジファンドの運用に使っている。どの銘柄のリターンが相対的に高くなるかを、世界の参加者と同じ課題で予測できる。[Numeraiのトーナメント概要](https://docs.numer.ai/)

## どこが気になったか

ひとつは、上位に入った人がモデルをどう作ったか、本人のコードを読んで学べること。たとえばmdo氏は2020年の投稿で当時の上位3位入りに触れ、自身のモデルに使った検証方法を公開している。過去の期間で学習し、それより後の期間で設定を評価する例で、どこで時間を区切ったかまで読める。実際のモデルでは設定の探索範囲を変えたそうだ。自分でもまず、この検証の組み方を試したい。[mdo氏の解説とコード例](https://forum.numer.ai/t/era-wise-time-series-cross-validation/791)

もうひとつは、自分で学習したモデルをNumerai上で動かせること。通常は手元で計算した予測値を提出するので、モデルの実装を公開するかは参加者が決められる。Model Uploadsを選ぶと、学習済みモデルと予測用の関数を登録でき、Numerai側で新しいデータに対する予測と提出が行われる。手元で良かったモデルが、その後のラウンドでも通用するかを追ってみたい。[提出方法](https://docs.numer.ai/numerai-tournament/submissions)・[Model Uploads](https://docs.numer.ai/numerai-tournament/submissions/model-uploads)

## 次にやってみること

1. 公式のサンプルモデルを動かし、期間ごとの予測スコアを残す。これを自作モデルの比較対象にする。[公式サンプル](https://github.com/numerai/example-scripts)
2. mdo氏の例を参考に、過去の期間だけを使って自作モデルの設定を選ぶ。最後に取っておいた期間で、公式サンプルと同じ条件で比べる。
3. 自作モデルをModel Uploadsに登録し、最初のラウンドで予測が提出されるところまで確かめる。その後はラウンドごとの成績を追い、手元での評価と見比べる。

2026-12-05に資料を確認。モデルの学習・提出はこれから。

[金融・機械学習の一覧へ戻る](index.md)
