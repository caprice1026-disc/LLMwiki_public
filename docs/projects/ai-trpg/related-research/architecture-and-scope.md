---
id: 4db0df23-9509-46b3-a42f-1029bd8300e9
title: "現行設計と研究の接点：worker・Engine・記憶の境界"
category: ai-trpg-research
tags: ["ai-trpg", "architecture", "memory", "evidence"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# 現行設計と研究の接点

## 確認した対象版

2026-11-13に、AI_RPGのmainとローカルHEADが `5483fa1386b022a627ac945fa77706aa350e86d9` で一致することを確認しました。以下はその版の設計・コード読解で、システムを起動して確かめた結果ではありません。Wikiの表示名AI_TRPG_と、参照先リポジトリ名AI_RPGを区別して記録します。

## 維持する設計

| 根拠 | 確認した内容 | 今回の評価案への接続 |
| --- | --- | --- |
| ADR-0013 | workerが用途別Agentの受け渡しを順に行う。AgentへEngine・DB更新toolを渡さない | 入出力と根拠の保持をworker境界で観測する |
| ADR-0013 | 認可、grounding、予算・再試行はApplication側。Engineが判定と数値結果を確定 | 記憶の品質評価と、状態更新権限を分離する |
| ADR-0016 | 核心の事実とCampaignの定義versionを固定。追加事実は整合性検証を通して保存 | 要約を確定事実の代わりにせず、対象版と元の根拠へ戻れるようにする |
| ADR-0016 | 発見と移動を分離。描写再試行でゲーム処理を重複実行しない | 移動の先取りや、確定結果の重複を回帰例にする |

出典：[ADR-0013固定版](https://github.com/caprice1026-disc/AI_RPG/blob/5483fa1386b022a627ac945fa77706aa350e86d9/docs/adr/0013-pydantic-ai-orchestration.md)、[ADR-0016固定版](https://github.com/caprice1026-disc/AI_RPG/blob/5483fa1386b022a627ac945fa77706aa350e86d9/docs/adr/0016-bounded-open-scenario.md)。表の右列は今回の提案です。

## Director・SceneGMと実装の対応

[アーキテクチャ文書の第6〜8節](https://github.com/caprice1026-disc/AI_RPG/blob/5483fa1386b022a627ac945fa77706aa350e86d9/docs/ai-trpg-architecture-v0.1.md)では、SceneGMをNarrative GMへ読み替えています。Directorは非同期のProposalを通す構想で、本格的な計画生成や長期Memoryの導入範囲は別途決める扱いです。

現行の[用途別LLM port](https://github.com/caprice1026-disc/AI_RPG/blob/5483fa1386b022a627ac945fa77706aa350e86d9/src/ai_rpg/application/ports/llm.py)には、NarrativeGenerator、IntentExtractor、ResultNarratorがあります。「DirectorとSceneGMが自由に相談する既存システム」として実験を記述するのは不正確です。まずこの用途別処理とContext組立を評価対象にし、未導入の役割分担は別の実験条件として扱います。

## 記憶に付ける情報

既存の[ContextFragment](https://github.com/caprice1026-disc/AI_RPG/blob/5483fa1386b022a627ac945fa77706aa350e86d9/src/ai_rpg/contracts/context.py)には、source、trust_level、access_scope、contentがあります。設計上の要約・記憶はderivedであり、Canonicalの代替ではありません。

今回提案するfact_ref・元Event・状態の版・条件・反証・未確定事項は、評価用データの追加案です。ContextFragmentにすべて実装済みという意味ではありません。また、全ての事実が既存のfact_refを持つとも限らないため、IDのない評価根拠には評価データ内だけの識別子を与え、出典を対応付けます。

## コスト計測の前提

ADR-0013は呼出回数の予算管理を維持する一方、usage・request ID・latencyの追加永続記録を後続扱いにしています。したがって「既存ログから正確なトークン費用をそのまま取れる」とは仮定しません。実験では使用モデルの版、物理要求数、判明した入出力token、所要時間を評価用に計測し、取得できない項目は未計測とします。[実行時予算のADR-0008](https://github.com/caprice1026-disc/AI_RPG/blob/5483fa1386b022a627ac945fa77706aa350e86d9/docs/adr/0008-runtime-defaults.md)

## 今回の範囲

ユーザーの依頼は、関連研究をPrivate Wikiへ整理することです。以下は採用前の研究案であり、AI_RPGのコード、DB、実行時の指示は変更していません。

- [根拠保持の評価案](evidence-retention-evaluation.md)で、まず欠落箇所を測る。
- [EMMA](emma.md)を参考に、原因に対応する処理へ修正候補を限定する。
- [記憶圧縮の研究](memory-fails-group-decisions.md)と[TeamGym](teamgym.md)を参考に、根拠の内容と伝達経路を別々に評価する。
- 11月対象の追加研究を踏まえた[原記録へ戻る評価](evidence-retrieval-evaluation.md)では、記録の参照・取得をworkerの権限確認へ接続する。

[関連研究へ戻る](index.md)
