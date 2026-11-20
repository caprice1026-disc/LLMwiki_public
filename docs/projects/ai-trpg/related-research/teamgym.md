---
id: bc0b6b8a-81e6-42be-a1db-45653d0a5a23
title: "TeamGym：検索と情報共有の失敗を分けて測る"
category: ai-trpg-research
tags: ["ai-trpg", "agents", "retrieval", "evaluation"]
status: approved
visibility: public
created: 2026-11-13
updated: 2026-11-20
evidence: mixed
---

# TeamGym：検索と情報共有の失敗を分けて測る

## 論文で確認したこと

TeamGymは、判断に必要な根拠をPIU（Pivotal Information Unit）という単位で特定し、その集合を構成します。集合全体では十分で、一要素を外すと不十分という条件を使いますが、世界に唯一の最小集合を証明したものではありません。[本文v1 §3.2](https://arxiv.org/pdf/2610.37571v1)

8モデル・12コーパスの比較では、単体へ全PIUを渡す条件が63.4%、複数AgentへPIUを直接配る条件が40.5%、資料から取得させる条件が20.6%。差は22.9／19.9ポイントです。これは1人1PIU・Coordinatorによる発言者選択の集計であり、あらゆる構成の平均ではありません。[§4.2、Figure 5](https://arxiv.org/pdf/2610.37571v1)

学習実験は各1ランなどの制約があり、共通目標を持つチームを対象としています。NPCの欺瞞や目的不一致への効果は示していません。[§5、§7](https://arxiv.org/pdf/2610.37571v1)

## AI_TRPG_で役立つ場面

以下は独自提案です。「正しい判断ができなかった」という結果を、必要事実の取得前、workerの受け渡し、受領後の推論という段階へ分ける用途が考えられます。

ユーザー提案の直接提示・現行記憶・構造化要約の比較は、改善効果を見る主実験にできます。ただし、役割分担の影響を診断するには「同じ役割構成へ必要事実だけを直接配る」条件も必要です。資料取得のある条件との差では構成と予算をそろえ、取得処理の影響を見ます。単体との比較はAgent数や通信そのものも変わるため、単なる取得性能差とは呼びません。[具体的な条件表](evidence-retention-evaluation.md)

事実IDが文章内に現れただけで、意味が正しく伝わったとは判定しません。対応する内容、否定、成立条件、現在の状態の版まで照合する案です。受け渡し元にすでに欠けていた事実と、workerの受け渡しで失われた事実も分けて集計します。

## 未検証と次に調べること

TRPGの必要事実集合は、人が判断問題を限定して作成します。特定の台詞や経路への一致を求めず、合法な別解を認める必要があります。全情報を与える診断はオフラインに限定し、秘密を知ることによる性能向上を、実運用で使える改善として数えない方針です。

## 出典と公開状況

- 原題：TeamGym: A Gym for Team Decision-Making by AI Agents with Distributed Information
- 著者：Chanwoo Park、Jaywoong Jeong、Zachary Wojtowicz、Yubin Kim、Taekyun Lee、Kaiqing Zhang、Asuman Ozdaglar
- [書誌・初回版](https://arxiv.org/abs/2610.37571v1)：2026-10-27 17:15:54 UTC提出
- [PDF v1](https://arxiv.org/pdf/2610.37571v1)：2026-11-13確認。89ページ。方法、比較条件、結果、限界、Reproducibility Statementを参照。追試未実施
- [研究紹介サイト](https://teamgym.vercel.app/index.html)：Playgroundへの導線あり。デモは実行していない
- 再現用コード：PDFのReproducibility Statementは公開予定。書誌・本文・紹介サイト・関連検索では研究固有の公開ソースを確認できず。デモの存在をコード公開とは扱っていない

[関連研究へ戻る](index.md)
