---
id: bbeb6599-9df7-423d-ba0b-76be82144f3a
title: "bot_researchの研究案内：結果・限界・再開条件"
category: bot-research
tags: ["bot-research", "crypto", "prediction-market", "index"]
status: approved
visibility: public
created: 2026-11-11
updated: 2026-11-20
evidence: mixed
---

# bot_researchの研究案内

暗号資産・予測市場の14プロジェクトを、11のテーマ記事にまとめた入口。**再利用できるのは、利益が出た条件だけでなく、採用根拠が得られなかった結果と、そこまでの検証方法でもある。** まず下表で関心のあるテーマを選び、詳細記事の「未検証」「再開条件」を合わせて読む。

資料確認日は2026-11-11。対象は[bot_researchの固定版](https://github.com/caprice1026-disc/bot_research/tree/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f)、commitは `9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f`。今回の取込は保存資料の読解であり、元実験の再実行ではない。プロジェクトの実行範囲は[元の全体README](https://github.com/caprice1026-disc/bot_research/blob/9fa97ba4119e4cfd19f9f9f3ec287a1f576fbd6f/README.md)を参照。

## テーマから読む

| 記事 | まず押さえること |
| --- | --- |
| [Polymarket BTC 5分](polymarket-btc.md) | 短い標本の黒字が拡張後に損失へ。収集行数と使える標本数は違う |
| [Polymarket天気](polymarket-weather.md) | 追加研究は黒字だが、単純な対照との差は不確か。予報の追加価値は未確認 |
| [Base LP](base-lp.md) | 手数料が費用を上回っても保有継続に劣後。7日要求に対し約13.6時間のみ |
| [JPYC裁定とLP](jpyc-arbitrage/index.md) | DEX売却と1円償還は別の出口。償還待ちと有限資本を含めて評価する |
| [Pre-IPO市場](preipo-cross-dex.md) | 持続する価格差と即時に確定できる利益は違う。元データ未保存・未再現 |
| [BTC先物の相場局面](binance-btc-regimes.md) | 局面の分類はそのまま利益にならない。READMEと保存結果の期間も不整合 |
| [SwingGuard適応](swingguard.md) | 日次配分と短周期のリスク制御を分離。保存結果はLLMなしの固定ルール |
| [EvoQuantLab適応](evoquantlab.md) | 探索を複雑にしても、ランダム探索などに対する優位性を確認できず |
| [決済方策比較](exit-policy.md) | 同じ買付条件で比較しても、MLPへの強化学習追加による改善は未確認 |
| [Hyperliquid AI Trader](hyperliquid-ai-trader.md) | Testnet注文経路とオフラインの収益研究を区別。初期戦略はDD停止 |
| [LLMポジション管理](llm-position-management.md) | 継続保有・復旧の検証は進んだが、LLM比較は1日で不確定。STGは接続前 |

## 関連研究の追補（2026-11-13）

[AI暗号資産トレーダーの関連研究](related-research/index.md)に、2週分の主要6論文を追加した。[比較とBinance検証](related-research/comparison.md)では、著者報告と独自の計算を区別する。既存22方式の事後審査は全条件通過0件。旧簡易清算コードの価格ギャップ時の見逃しも記録した。上の11テーマは11月11日時点の取込を保持し、この追補は別の実験・確認日として読む。

## 他の研究にも使える知見

- **データ不足と損益ゼロを分ける。** 0取引が、機会なし・取得不足・条件による見送りのどれなのかで意味が変わる。[BTC](polymarket-btc.md)、[天気](polymarket-weather.md)
- **利益額には比較対象と出口を添える。** 手数料収入だけでLPを評価せず、未償還の評価益を現金化済み利益に含めない。[Base LP](base-lp.md)、[JPYC](jpyc-arbitrage/index.md)
- **条件を変えて成績が改善したら、取引対象の入替えを確かめる。** 同じ約定への費用追加と、条件変更後の別の約定集合は比較の意味が違う。[BTC](polymarket-btc.md)、[天気](polymarket-weather.md)
- **複雑な手法には単純な対照を置く。** 局面分類、因子探索、強化学習が、固定ルールや保有継続を上回るかを同じ条件で測る。[局面分析](binance-btc-regimes.md)、[因子探索](evoquantlab.md)、[決済比較](exit-policy.md)
- **動作検証と収益性の検証を分ける。** 再開一致や会計照合は重要だが、実市場での優位性の証拠ではない。[ポジション管理](llm-position-management.md)
- **修正の存在と過去結果への影響を分ける。** 不具合、修正範囲、旧結果に影響した件数、再学習の有無を残す。[決済比較](exit-policy.md)、[因子探索](evoquantlab.md)

## 元プロジェクトとの対応

| 元リポジトリ内のプロジェクト | このWikiの記事 |
| --- | --- |
| Polymarket_5m_btc | [BTC 5分市場](polymarket-btc.md) |
| polymarket-strategy-lab | [BTC 5分市場](polymarket-btc.md)、[天気市場](polymarket-weather.md) |
| weather-polymarket-research | [天気市場](polymarket-weather.md) |
| base-lp-research | [Base LP](base-lp.md) |
| binance-btcusdt-futures-research | [相場局面分析](binance-btc-regimes.md) |
| jpyc-arbitrage-research | [JPYC裁定とLP](jpyc-arbitrage/index.md) |
| research/preipo-cross-dex-20261031 | [Pre-IPO市場](preipo-cross-dex.md) |
| hyperliquid-ai-trader | [AI Trader](hyperliquid-ai-trader.md) |
| llm-position-management | [ポジション管理](llm-position-management.md) |
| llm-position-management-stg | [ポジション管理](llm-position-management.md) |
| trading-core | [ポジション管理](llm-position-management.md) |
| swingguard-research | [SwingGuard適応](swingguard.md) |
| evoquantlab-research | [EvoQuantLab適応](evoquantlab.md) |
| exit-policy-research | [決済方策比較](exit-policy.md) |

## 確かさの読み方

各記事の「確認した結果」は、固定版の資料にその記録があることを指す。今回の担当が元データから計算し直したという意味ではない。元資料に記録された判断、そこから整理した仮説、未検証事項は本文で区別した。初期報告を後続研究が修正した場合も、経緯を残している。

ここで扱う費用・契約・モデル名は研究当時の条件。今も同じとは確認していない。元データ・全台帳・モデル重みの多くはGit管理外であり、再開時は各記事の入力確保とhash照合から始める。

## 用語の手引き

| 用語 | このWikiでの意味 |
| --- | --- |
| PnL / 純損益 | 利益と損失の差。費用やAPI料金をどこまで含むかも確認する |
| DD | 資産高値からの下落率。停止判定用のDDと全期間の最大DDは一致しない場合がある |
| bp / bps | 1bpは0.01%。5bpは0.05% |
| スリッページ | 想定した価格から、約定価格が不利になるずれ |
| Funding | 無期限先物の保有者間で授受する資金調達料 |
| walk-forward | 過去だけで学習し、その後の期間で評価する手順を時系列順に繰り返す方法 |
| paper / shadow | 実注文せず、売買や判断を仮想的に記録する評価 |
| partial / inconclusive | それぞれ未完了・品質上の制約あり、結論を出す根拠が不十分という状態 |

## 記録の範囲

2026-11-11の初回取込では、本研究をPrivate Wikiへ整理した。2026-11-20のユーザー指示により、記事をPublic Wikiにも登録した。戦略の採用・追加実験・実取引・配備の判断は、この資料の整理・公開とは別に扱う。

- [プロジェクト別ナレッジ](../index.md)
