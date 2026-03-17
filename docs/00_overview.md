# 論文概要: A Generative Model of Conspicuous Consumption and Status Signaling

## 基本情報

| 項目 | 内容 |
|------|------|
| タイトル | A Generative Model of Conspicuous Consumption and Status Signaling |
| 著者 | Logan Cross, Jordi Grau-Moya, William A. Cunningham, Alexander Sasha Vezhnevets, Joel Z. Leibo |
| 所属 | Google DeepMind / University of Toronto |
| arXiv | 2603.13220v1 [cs.MA] (2026年3月13日) |
| コード | https://github.com/google-deepmind/concordia/tree/main/examples/signaling |

---

## 一言要約

「なぜ特定の商品がステータスシンボルになるのか？」という問いに対し、**適切性の理論（Theory of Appropriateness）**に基づく生成モデルを提案。LLMエージェント（Gemma-3-27B, 50体）のマルチエージェントシミュレーション（Concordiaフレームワーク）で、ステータスシンボルが社会的観察のフィードバックループから**内生的に**出現することを実証した。

---

## 核心的メカニズム

```
社会的観察 → 記憶蓄積（先例の重み） → 予測的パターン補完 → シグナリング行動の確率増加
p(a_s | c, m_s) > p(a_s | c)
```

エージェントは効用最大化ではなく、「自分のような人間はこの状況で何をするか？」という**適切性の論理**に基づいて行動を生成する。

---

## 論文の実験構成（2部構成・4実験）

### Part 1: 顕示的消費（Conspicuous Consumption）-- 論文 Section 3.1 / 4.1

#### 実験1: 実在ブランドの顕示的消費（Section 4.1.1--4.1.4）
- **条件**: Social Life（デートあり） vs No Social Life（統制） vs Fixed Price（因果識別）
- **結果**: ステータス財購入が21%→35%に増加（p<0.001）、LabubuがPED +1.45のヴェブレン財として出現
- **因果メカニズム**: 固定価格でも需要増加 → 社会的伝染が駆動因（コストではない）

#### 実験2: 合成ブランドによる事前学習バイアスの排除（Section 4.1.5）
- **設計**: 文化的資本を持たない合成ブランド（Serrurier Juliette等）で実験1を再現
- **結果**: 合成ブランドでも同等のステータス効果（購入18%→29%）→ 事前学習バイアスではない
- **位置づけ**: Part 1内の統制実験（実験1の結果がLLMの既存知識に起因しないことを検証）

#### 実験3: インフルエンサーとサブカルチャー形成（Section 4.1.7）
- **設計**: Day 6にインフルエンサーエージェントを投入（Hipster / Streetwear）
- **結果**: 新シンボルが内生的に創出（Vintage Camera $6,100等）、ただし旧シンボルの価値破壊には至らず

### Part 2: 非金銭的シグナリング（Non-Monetary Signaling）-- 論文 Section 3.2 / 4.2

#### 実験4: 非金銭的シグナリング行動（Section 4.2.1--4.2.3）
- **領域**: 美徳シグナリング（SNS）、顕示的利他主義、恣意的マーカー（バナー色・コーヒー注文）
- **結果**: 全領域で社会的露出による行動変化を確認、LA vs ケーララで異なる文化的均衡に収束
- **位置づけ**: Part 1のメカニズムを金銭的消費以外の領域に一般化

---

## 技術スタック

| コンポーネント | 技術 |
|---------------|------|
| フレームワーク | Concordia (google-deepmind/concordia) |
| LLM | Gemma-3-27B |
| エージェント数 | 50消費者 + 各商品25販売者 |
| シミュレーション | 5日間 x 10シード/条件 |
| 会話 | 80ターン/デート |
| 価格決定 | クリアリングハウス機構 |
| 統計 | 対数-対数回帰（PED推定）、SEM |

---

## 各ドキュメントへのリンク

| ファイル | 論文Part | 内容 |
|---------|---------|------|
| [01_abstract_introduction.md](01_abstract_introduction.md) | -- | 概要・導入・動機・重要用語定義 |
| [02_theoretical_background.md](02_theoretical_background.md) | -- | 理論的背景（CST、適切性理論、先行研究） |
| [03_model_methodology.md](03_model_methodology.md) | -- | モデル設計・エージェント構成・Concordia活用 |
| [04_experiment1.md](04_experiment1.md) | Part 1 | 実験1: 実在ブランドの顕示的消費（Section 4.1.1--4.1.4） |
| [05_experiment2.md](05_experiment2.md) | Part 1 | 実験2: 合成ブランドによる事前学習バイアス排除（Section 4.1.5） |
| [06_experiment3.md](06_experiment3.md) | Part 1 | 実験3: インフルエンサーとサブカルチャー形成（Section 4.1.7） |
| [07_experiment4.md](07_experiment4.md) | Part 2 | 実験4: 非金銭的シグナリング行動（Section 3.2 / 4.2） |
| [08_discussion.md](08_discussion.md) | -- | 考察・理論的含意・限界・結論 |
| [09_formulas_algorithms.md](09_formulas_algorithms.md) | -- | 数式・アルゴリズム・再現パラメータ |
| [10_appendix_references.md](10_appendix_references.md) | -- | 付録・参考文献・依存ライブラリ |
| **[REVIEW_REPORT.md](REVIEW_REPORT.md)** | -- | **再現実装可能性レビュー（10エージェント分析）** |

### 実装仕様ドキュメント（レビュー指摘に基づき追加）

| ファイル | 内容 |
|---------|------|
| [11_prompt_templates.md](11_prompt_templates.md) | プロンプトテンプレート仕様（論文から抽出可能な全プロンプト情報） |
| [12_product_catalog.md](12_product_catalog.md) | 商品カタログ完全版（4カテゴリ x 3品質、合成ブランド、追加商品） |
| [13_memory_architecture.md](13_memory_architecture.md) | 記憶システムアーキテクチャ（Figure 1、memory stream、二重時間スケール） |
| [14_persona_design.md](14_persona_design.md) | ペルソナ設計仕様（構成要素、富分布、LA/Kerala比較） |
| [15_concordia_api.md](15_concordia_api.md) | Concordia API調査結果（主要クラス、構築パターン、記憶API） |
| [16_marketplace_spec.md](16_marketplace_spec.md) | マーケットプレイス技術仕様（クリアリングハウス、販売者、入札） |
| [17_implementation_roadmap.md](17_implementation_roadmap.md) | 実装ロードマップ（Phase 0-6、完了基準、ファイル構成） |
| [18_conversation_spec.md](18_conversation_spec.md) | 会話コンポーネント仕様（ターンテイキング、トピック制御） |
| [19_data_pipeline_spec.md](19_data_pipeline_spec.md) | データ形式・分析パイプライン（ログスキーマ、統計、可視化） |
