---
id: a58b6383-ef77-4f23-9f78-f54c3aedc900
title: "Agent-as-a-Verifier：語りの主張を根拠と照合する"
category: ai-trpg-research
tags: ["ai-trpg", "agents", "evaluation"]
status: approved
visibility: public
created: 2026-12-03
updated: 2026-12-03
evidence: mixed
---

# Agent-as-a-Verifier：語りの主張を根拠と照合する

Agent-as-a-Verifier: From Scores to Evidence for General Verification（初回版 2026-11-25）

## 論文で確認されたこと

単一スコアを返す検証器に対し、課題から「何を確認すべきか」を先に抽出し、実行ログや成果物から根拠を探して項目ごとの判定を残す。著者らは6つのLLM役割を決められた順序で呼び出し、TerminalBenchの445件の実行記録で既存の検証器を上回ったと報告した。意味の判定にはモデルを使うため、根拠が付くことは形式的な証明を意味しない。

## AI_RPGで小さく試す案

保存済みの20局面で、SceneGMの語りから「鍵を入手した」「隣の部屋へ移動した」などの主張を抽出し、Engineが確定したEventと照合する。HP・所有者・位置は値で突き合わせ、言い換えだけをモデル判定に回す。各判定にEventの参照先を残し、証拠不足と明確な矛盾を区別する。

単純な一括採点と比較し、人手で埋め込んだ矛盾の検出率、正しい語りの誤検出率、判定保留率、処理時間を測る。検証器には状態の更新権限を与えない。著者評価は端末作業が中心で、実行ループに入れた検証は遅延が約10倍になる条件があった。TRPGのライブ進行での効果は未検証。

## 出典

2026-11-27に確認。論文の実験結果は著者報告で、追試は行っていない。[論文本体 v1](https://arxiv.org/html/2611.34132v1)・[書誌と版履歴](https://arxiv.org/abs/2611.34132)・[著者の実装](https://github.com/sunyxedu/General-Verifier)

[関連研究へ戻る](index.md)
