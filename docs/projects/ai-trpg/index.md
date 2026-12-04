---
id: e5686a43-c687-4d97-baae-362fec1fba06
title: "AI_TRPG_"
category: ai-trpg
tags: ["ai-trpg", "agents", "memory", "index"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-12-04
evidence: mixed
---

# AI_TRPG_

AIによるTRPGの進行、記憶、判断の整合性を調べるプロジェクトの入口です。表示名はユーザー指定のAI_TRPG_とし、今回の設計照合には[AI_RPGリポジトリ](https://github.com/caprice1026-disc/AI_RPG/tree/5483fa1386b022a627ac945fa77706aa350e86d9)を使っています。

## テーマから読む

| テーマ | 内容 |
| --- | --- |
| [関連研究](related-research/index.md) | 記憶の更新・検索、Agent間の情報共有、行動条件の検証、語りと確定Eventの照合を扱う13論文と評価案 |

最初の評価候補として、[記憶に必要な根拠が残ったかを測る評価](related-research/evidence-retention-evaluation.md)を整理しました。続く提案では、[要約から原記録へ戻る評価](related-research/evidence-retrieval-evaluation.md)を追加しています。ユーザーの約20局面の比較案を、それぞれ異なる問いに対応する検証計画として具体化しました。実装・実モデル実験・ゲームの試遊は今回の調査では行っていません。

## 設計との対応

[現行設計と研究の接点](related-research/architecture-and-scope.md)に、ADR-0013・ADR-0016、用途別LLM処理、Director／SceneGMの呼び方をまとめています。論文の報告、リポジトリで確認した設計、今回の提案を各記事で区別しています。

[プロジェクトへ戻る](../index.md)
