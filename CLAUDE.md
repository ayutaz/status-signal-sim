# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## プロジェクト概要

論文 "A Generative Model of Conspicuous Consumption and Status Signaling" (Cross et al., 2026, arXiv:2603.13220v1) の再現実装プロジェクト。LLMベースのマルチエージェントシミュレーションにより、ステータスシグナリング行動の内生的出現を検証する。

## 論文の核心

- **理論**: 適切性の理論（Theory of Appropriateness）に基づき、ステータスシンボルが社会的観察と予測的パターン補完のフィードバックループから内生的に出現する
- **中心仮説**: `p(a_s | c, m_s) > p(a_s | c)` — 社会的記憶が「先例の重み」としてシグナリング行動確率を増加させる
- **原実装**: Concordiaフレームワーク上でGemma-3-27Bを使用

## 技術スタック

- Python 3.10+
- パッケージ管理: **uv** (`uv add` でインストール、pip不可)
- Concordia: `gdm-concordia>=2.4.0` (PyPIパッケージ名。`concordia`ではない。インストール済み)
- LLM: Gemma-3-27B (原論文) — Concordiaの `LanguageModel` ABC (`sample_text`/`sample_choice`) を実装すれば任意LLMに接続可能
- 原論文コード: https://github.com/google-deepmind/concordia/tree/main/examples/signaling

## 再現に必要な主要コンポーネント

1. **エージェント認知アーキテクチャ**: 適切性の論理に基づく3問プロンプト（状況認識・自己認識・行動決定）
2. **マーケットプレイス**: 4カテゴリ(Food/Clothing/Gadgets/Accessories) x 3品質階層、クリアリングハウス価格決定
3. **社会的インタラクション**: ファーストデート（80ターン会話、衣服/アクセサリーの視覚的観察）
4. **記憶システム**: 観察・会話・振り返りの蓄積
5. **リハイドレーション機構**: エージェント状態の保存・復元（インフルエンサー介入実験用）

## 実験条件

| 条件 | Market | Daily Events | Social Dates | 価格 |
|------|--------|-------------|-------------|------|
| Social Life | 5ラウンド/日 x 5日 | 3イベント/日 | 80ターン/日 | 動的 |
| No Social Life | 25ラウンド連続 | なし | なし | 動的 |
| Fixed Price | 5ラウンド/日 x 5日 | 3イベント/日 | 80ターン/日 | 固定 |

## 主要パラメータ

- エージェント: 50消費者 + 各商品25販売者
- シミュレーション: 5日間（介入実験は10日間）
- シード: 10/条件
- 初期資産: 混合分布 (μ_poor≈500, μ_rich>100,000)
- 統計: 対数-対数回帰(PED推定)、SEM誤差棒

## Concordia APIの要点

- エージェント: `EntityAgent` = `ContextComponent`群 + 1つの`ActingComponent`で構成
- 適切性の論理 → `SituationPerception` + `SelfPerception` + `PersonBySituation` の3コンポーネントに対応
- 記憶: `AssociativeMemoryBank` (DataFrame + 埋め込みベクトル、コサイン類似度/recency検索)
- 会話: `conversational.py` のターンテイキング + `CONVERSATION_DYNAMICS_QUESTION`（Converge/Diverge判断）
- GameMaster: `EntityAgent` + GM専用コンポーネント (`MakeObservation`, `NextActing`, `EventResolution`, `PayoffMatrix`)
- LLM: `LanguageModel` ABC → OpenAI/Gemini/Ollama/vLLM等のアダプタあり

## 実装ロードマップ

Phase 0 → 環境構築 (完了: gdm-concordia インストール済み)
Phase 1 → 最小マーケットプレイス (5エージェント, 1カテゴリ)
Phase 2 → 認知アーキテクチャ統合 (適切性プロンプト + 記憶)
Phase 3 → 社会的インタラクション (80ターンデート会話)
Phase 4 → フルスケール (50エージェント, 全条件, 10シード)
Phase 5 → 統計分析パイプライン
Phase 6 → 拡張実験 (インフルエンサー, 非金銭的シグナリング)

詳細は `docs/17_implementation_roadmap.md` を参照。

## ドキュメント構成

論文の詳細分析は `docs/` ディレクトリにある。`docs/00_overview.md` が全体の統合概要。
- `docs/01-10`: 論文の各セクション分析
- `docs/11-19`: 実装仕様ドキュメント（プロンプト、カタログ、API、ロードマップ等）
- `docs/REVIEW_REPORT.md`: 再現実装可能性レビュー
