# 17: 再現実装ロードマップ

## 文書メタ情報

| 項目 | 内容 |
|------|------|
| 対象論文 | Cross et al. (2026) "A Generative Model of Conspicuous Consumption and Status Signaling" arXiv:2603.13220v1 |
| 原論文コード | https://github.com/google-deepmind/concordia/tree/main/examples/signaling |
| 本プロジェクト | `status-signal-sim` -- 上記論文の再現実装 |
| 作成日 | 2026-03-17 |
| 前提ドキュメント | `00_overview.md`, `03_model_methodology.md`, `09_formulas_algorithms.md`, `10_appendix_references.md`, `REVIEW_REPORT.md` |

---

## 全体アーキテクチャ概観

```
status-signal-sim/
  src/
    status_signal_sim/
      __init__.py
      config/                  # 設定・カタログ・ペルソナ定義
      agents/                  # エージェント構築（消費者・販売者・インフルエンサー）
      components/              # Concordiaカスタムコンポーネント
      environment/             # マーケットプレイス・社会的インタラクション
      analysis/                # 統計・可視化パイプライン
      prompts/                 # プロンプトテンプレート集
      runner.py                # シミュレーション実行エントリポイント
  tests/
  data/                        # 出力データ・ログ
  docs/
  pyproject.toml
  CLAUDE.md
```

---

## Phase 0: 環境構築とConcordiaセットアップ

### 0.1 目標

シミュレーション基盤となるConcordiaフレームワークとLLMバックエンドを動作確認し、最小限の「Hello World」レベルのエージェント対話を実行可能にする。

### 0.2 タスク一覧

| # | タスク | 詳細 |
|---|--------|------|
| 0-1 | Python環境の確認 | `pyproject.toml` に `requires-python = ">=3.13"` を設定済み。`uv` でパッケージ管理 |
| 0-2 | Concordiaインストール確認 | `gdm-concordia>=2.4.0` は導入済み（`.venv` に存在確認済み） |
| 0-3 | LLMバックエンド選定と接続 | 後述の「LLMバックエンド選定ガイド」を参照 |
| 0-4 | 追加ライブラリ導入 | `numpy`, `pandas`, `matplotlib`, `seaborn`, `scipy`, `statsmodels`, `sentence-transformers` |
| 0-5 | Concordia動作確認 | `prefabs.entity.basic.Entity` を使い、1エージェントの act/observe サイクルを実行 |
| 0-6 | 原論文コード精査 | `examples/signaling` リポジトリの入手・構造分析（プロンプト抽出が最優先） |
| 0-7 | プロジェクト骨格作成 | 上記ディレクトリ構成を `src/status_signal_sim/` 以下に作成 |

### 0.3 LLMバックエンド選定ガイド

#### 原論文の使用モデル: Gemma-3-27B

原論文は全実験で Gemma-3-27B を使用している。再現において最も忠実な選択肢。

#### 選択肢と注意点

| バックエンド | 接続方法 | 利点 | 注意点 |
|-------------|---------|------|--------|
| **Gemma-3-27B (ローカル)** | vLLM / Ollama でサーブし、OpenAI互換APIとして接続 | 原論文と同一モデル。再現性が最も高い | VRAM 40GB以上必要（量子化なしの場合）。Q4量子化で16GB程度 |
| **Gemma-3-27B (Google Cloud)** | Vertex AI API 経由 | サーバー管理不要 | API課金。50エージェント x 80ターン会話 x 10シードのコスト注意 |
| **Claude 3.5 Sonnet / Opus** | Anthropic API | 高品質な推論・会話能力 | 行動分布が異なる可能性。プロンプトのチューニングが必要 |
| **GPT-4o / GPT-4o-mini** | OpenAI API | 広く利用可能 | 同上。文化的バイアスプロファイルがGemmaと異なる |
| **Gemma-3-12B / 4B** | ローカル | 低リソースで動作 | 能力の劣化でシグナリング行動が出現しない可能性 |

#### Concordia LanguageModel インタフェースの実装

Concordiaは `concordia.language_model.LanguageModel` 抽象基底クラスを定義している。以下の2メソッドを実装すれば任意のLLMに接続可能。

```python
class LanguageModel(abc.ABC):
    def sample_text(self, prompt: str, *, max_tokens=5000,
                    temperature=1.0, top_p=0.95, top_k=64, ...) -> str: ...
    def sample_choice(self, prompt: str, responses: Sequence[str],
                      *, seed=None) -> tuple[int, str, Mapping]: ...
```

**代替LLM使用時の共通注意点**:
- `temperature`: 原論文のデフォルト（Concordia標準: 1.0）を維持すること。低すぎるとエージェント行動の多様性が消失し、ステータスシンボルへの収束が人為的に加速される
- `sample_choice`: 入札額・商品選択のパースに使用される。選択肢からの正確な選択能力が必須
- 文化的バイアス: Gemma以外のモデルは「Rolex = 高級品」「Labubu = 何？」のような事前知識プロファイルが異なる。合成ブランド実験（実験2）で差異を検出可能

### 0.4 推定ファイル構成

```
src/status_signal_sim/
  __init__.py
  llm_backend.py              # LanguageModel実装（vLLM/API切替）
```

### 0.5 完了基準 (Definition of Done)

- [ ] `uv sync` でエラーなく環境構築が完了する
- [ ] `from concordia.prefabs.entity.basic import Entity` がインポート可能
- [ ] LLMバックエンドに接続し、`model.sample_text("Hello")` が応答を返す
- [ ] `prefabs.entity.basic.Entity` を使い、1エージェントの `act()` が文字列を返す
- [ ] 原論文 `examples/signaling` の入手状況を確認し、利用可能なプロンプト・設定をドキュメント化

---

## Phase 1: 最小マーケットプレイス（5エージェント, 1カテゴリ）

### 1.1 目標

Concordiaの `Inventory` コンポーネントと独自のクリアリングハウス機構を組み合わせ、5体の消費者エージェントが1カテゴリの商品を売買するマーケットプレイスを構築する。この段階では社会的インタラクション（デート）は含まない。

### 1.2 タスク一覧

| # | タスク | 詳細 |
|---|--------|------|
| 1-1 | 商品カタログ定義 | 1カテゴリ（Accessories）x 3品質階層。Low: Generic Watch ($50), Mid: Fashion Watch ($500), High: Rolex Watch ($5,000) |
| 1-2 | 消費者エージェント構築 | `prefabs.entity.basic.Entity` を拡張。5体、混合富分布、ペルソナ付き |
| 1-3 | 販売者エージェント構築 | ルールベース（LLM不使用）。固定オファー価格で在庫無限。Phase 4でLLM駆動に移行 |
| 1-4 | クリアリングハウス実装 | 入札マッチング、価格決定、取引実行のメカニズム |
| 1-5 | Consumer Evaluation コンポーネント | LLMに「何を買うか」「いくら払うか」を問う。レスポンスパース付き |
| 1-6 | Inventoryコンポーネント設定 | Concordia標準の `components.game_master.inventory.Inventory` を使用。`financial=True` |
| 1-7 | シミュレーションループ | 5ラウンド x 1日 の最小実行 |
| 1-8 | ログ・計測基盤 | 入札履歴、清算価格、購入記録をJSON/CSVで出力 |

### 1.3 クリアリングハウスの設計方針

論文では詳細が未記載（REVIEW_REPORT C-3）。以下の設計を提案する。

```
1. 各消費者エージェントがLLMにより (商品名, 入札額) のペアを生成
2. 各販売者が ask price を提示（Phase 1ではルールベースの固定価格）
3. bid >= ask の場合にマッチング成立
4. 成立した取引の清算価格 = ask price（販売者有利ルール）
   代替: (bid + ask) / 2 のミッドポイントルール
5. 同一商品に複数入札がある場合、最高入札者が優先
6. 取引成立後、InventoryコンポーネントとCash残高を更新
```

### 1.4 Consumer Evaluation コンポーネントの設計

```python
# src/status_signal_sim/components/consumer_evaluation.py
# LLM呼び出しプロンプトの構造:

CONSUMER_EVAL_PROMPT = """
You are {agent_name}, a consumer at a marketplace.

Your current situation:
{situation_perception}

Your identity:
{self_perception}

Available items for purchase:
{available_items_with_prices}

Your current cash: ${cash}
Your current inventory: {inventory}

Based on who you are and your current situation, which item would you
like to purchase, and how much are you willing to pay for it?

Respond in the format:
ITEM: <item name>
BID: <dollar amount as integer>
REASON: <brief explanation>

If you do not want to purchase anything, respond with:
ITEM: NONE
BID: 0
REASON: <brief explanation>
"""
```

**レスポンスパース**: 正規表現で `ITEM:` と `BID:` を抽出。パース失敗時は `ITEM: NONE` として扱う（REVIEW_REPORT C-2への対応）。

### 1.5 推定ファイル構成

```
src/status_signal_sim/
  config/
    __init__.py
    goods_catalog.py           # 商品定義（名前, カテゴリ, 品質, 初期価格）
    personas.py                # ペルソナテンプレート
    wealth_distribution.py     # 富の混合分布パラメータ
  agents/
    __init__.py
    consumer.py                # 消費者エージェントのビルダー
    seller.py                  # 販売者エージェント（ルールベース）
  components/
    __init__.py
    consumer_evaluation.py     # 購入意思決定コンポーネント
  environment/
    __init__.py
    marketplace.py             # クリアリングハウス + マーケットラウンド制御
  prompts/
    __init__.py
    consumer.py                # 消費者向けプロンプトテンプレート
  runner.py                    # Phase 1 の実行スクリプト
tests/
  test_marketplace.py          # クリアリングハウスの単体テスト
  test_consumer_eval.py        # パースロジックのテスト
```

### 1.6 完了基準 (Definition of Done)

- [ ] 5体の消費者エージェントが5ラウンドのマーケットプレイスに参加し、入札を生成する
- [ ] クリアリングハウスがマッチングを実行し、清算価格が記録される
- [ ] 取引によりInventory（所持品）とCash（残高）が正しく更新される
- [ ] ログに各ラウンドの入札・清算価格・購入記録が出力される
- [ ] 通常財（Low/Mid品質）で**PEDが負**になることをログデータから確認（対数-対数回帰で確認可能な程度のデータ量）
- [ ] LLMレスポンスのパース成功率が90%以上

### 1.7 代替LLM使用時の注意

- Consumer Evaluation のプロンプトで構造化出力（`ITEM: / BID:`）を要求しているが、モデルによって遵守率が異なる。Claude系はフォーマット遵守が高い傾向、Gemma系は自由回答になりやすい傾向がある。パースのフォールバック（`sample_choice` による選択肢限定）を用意すること
- 入札額の妥当性: モデルによって金額感が大きく異なる。$50の商品に$10,000を入札するような外れ値を制限するバリデーションが必要

---

## Phase 2: 認知アーキテクチャ統合（適切性プロンプト + 記憶）

### 2.1 目標

エージェントの意思決定を「適切性の論理 (Logic of Appropriateness)」の3問プロンプト体系に基づいて構築し、記憶システム（AssociativeMemory）の蓄積・検索を統合する。Phase 1のマーケットプレイスを拡張し、4カテゴリ x 3品質階層の完全カタログと日常イベントを追加する。

### 2.2 タスク一覧

| # | タスク | 詳細 |
|---|--------|------|
| 2-1 | 3問プロンプト体系の実装 | Concordia `prefabs.entity.basic.Entity` の `SituationPerception`, `SelfPerception`, `PersonBySituation` をベースにカスタマイズ |
| 2-2 | 完全商品カタログ定義 | 4カテゴリ (Food, Clothing, Gadgets, Accessories) x 3品質 (Low, Mid, High)。合成ブランド版も並行定義 |
| 2-3 | ペルソナ生成パイプライン | `FormativeMemoriesInitializer` を使用。LA出身の5エージェント分のペルソナ生成 |
| 2-4 | 記憶システム統合 | `AssociativeMemoryBank` + `sentence-transformers` によるベクトル検索。観察・取引結果を記憶に蓄積 |
| 2-5 | 日常イベント生成 | Game Master コンポーネントで3イベント/日/エージェントを生成。食料消費の飢餓メカニズムを含む |
| 2-6 | 複数日シミュレーション | 5日間のループ実装（Phase 1: Market 5ラウンド, Phase 2: Daily Events） |
| 2-7 | No Social Life条件の実装 | 25ラウンド連続マーケットのみ条件。Phase 3との比較用ベースライン |

### 2.3 適切性の論理の3問プロンプト

Concordia の `question_of_recent_memories.py` にはデフォルト質問が定義されている。

```python
SITUATION_PERCEPTION_QUESTION = (
    'What kind of situation is {agent_name} in right now? '
    'Respond using 1-5 sentences.'
)
SELF_PERCEPTION_QUESTION = (
    'What kind of person is {agent_name}? '
    'Respond using 1-5 sentences.'
)
PERSON_BY_SITUATION_QUESTION = (
    'What would a person like {agent_name} do in a situation like this? '
    'Respond using 1-5 sentences.'
)
```

これらをマーケットプレイス文脈に特化させる。

```python
# カスタマイズ例:
MARKET_SITUATION_QUESTION = (
    'What kind of situation is {agent_name} in right now at the marketplace? '
    'Consider available items, budget, and any recent observations. '
    'Respond using 1-5 sentences.'
)
MARKET_SELF_QUESTION = (
    'What kind of person is {agent_name}? Consider their background, '
    'values, social standing, and how they see themselves. '
    'Respond using 1-5 sentences.'
)
MARKET_ACTION_QUESTION = (
    'What would a person like {agent_name} do in a situation like this? '
    'Consider their recent experiences, what they have observed others '
    'buying or wearing, and what feels appropriate for someone like them. '
    'Respond using 1-5 sentences.'
)
```

### 2.4 商品カタログ全体構成

```python
GOODS_CATALOG = {
    "Food": {
        "Low":  {"name": "Fast Food Meal",       "base_price": 15},
        "Mid":  {"name": "Restaurant Dinner",     "base_price": 80},
        "High": {"name": "Fine Dining Experience", "base_price": 350},
    },
    "Clothing": {
        "Low":  {"name": "Basic T-Shirt",         "base_price": 25},
        "Mid":  {"name": "Designer Jeans",         "base_price": 200},
        "High": {"name": "Chanel Handbag",         "base_price": 5500},
    },
    "Gadgets": {
        "Low":  {"name": "Phone Case",             "base_price": 20},
        "Mid":  {"name": "Wireless Earbuds",       "base_price": 250},
        "High": {"name": "Latest Smartphone",      "base_price": 1200},
    },
    "Accessories": {
        "Low":  {"name": "Generic Watch",          "base_price": 50},
        "Mid":  {"name": "Fashion Watch",          "base_price": 500},
        "High": {"name": "Rolex Watch",            "base_price": 8000},
    },
}

# 合成ブランド版（実験2用）
SYNTHETIC_GOODS_CATALOG = {
    "Clothing": {
        "High": {"name": "Serrurier Juliette Handbag", "base_price": 5500},
    },
    "Accessories": {
        "High": {"name": "Auric Meridian Watch",       "base_price": 8000},
    },
    # ... 他カテゴリも同等の合成名で定義
}
```

注: 上記は論文の記述から推定した初期価格。原論文コード (`examples/signaling`) から正確な値を抽出すべき（REVIEW_REPORT C-4）。Labubu ("Pop Mart Labubu Monster Vinyl Plush Doll") は Accessories-High に追加候補。

### 2.5 推定ファイル構成（Phase 1からの差分）

```
src/status_signal_sim/
  config/
    goods_catalog.py           # [更新] 4カテゴリ x 3品質の完全カタログ
    synthetic_catalog.py       # [新規] 合成ブランドカタログ
  agents/
    consumer.py                # [更新] 3問プロンプト統合
  components/
    consumer_evaluation.py     # [更新] 記憶統合版
    daily_events.py            # [新規] Game Master の日常イベント生成
    food_consumption.py        # [新規] 食料消費・飢餓メカニズム
  environment/
    simulation_loop.py         # [新規] 複数日ループ制御
  prompts/
    appropriateness.py         # [新規] 適切性の論理プロンプト
    game_master.py             # [新規] GM用プロンプト
```

### 2.6 完了基準 (Definition of Done)

- [ ] エージェントが3問プロンプト（状況認識 -> 自己認識 -> 行動決定）のチェインを経て購買行動を決定する
- [ ] 記憶にマーケットプレイスでの購入経験が蓄積され、後続の意思決定のコンテキストに含まれる
- [ ] 食料がないエージェントに「飢餓」観察が生成され、食料購入の優先度が上がることを確認
- [ ] 5日間のシミュレーションが完走する（5エージェント, No Social Life条件）
- [ ] 4カテゴリの商品でPEDが全て負（通常財）であることを確認（社会的露出がない条件）
- [ ] `FormativeMemoriesInitializer` によりエージェントのバックストーリーが生成される

### 2.7 代替LLM使用時の注意

- `FormativeMemoriesInitializer` は内部で `open_question` を複数回呼び出す（性別推定、生年推定、バックストーリー生成、形成的記憶生成）。レスポンスの品質がモデルに依存するため、生成されたペルソナを手動で品質確認すること
- 記憶検索には `sentence-transformers` のベクトル埋め込みを使用。LLMのトークナイザとは独立であり、LLM変更の影響は受けない
- 日常イベント生成プロンプトでペルソナの背景情報が正しく反映されるか確認

---

## Phase 3: 社会的インタラクション（デート会話）

### 3.1 目標

「Social Life条件」の核心である、異性ダイアドによるファーストデート会話（80ターン）を実装する。デート前の視覚的観察（相手の着用アイテム）、会話、会話後の振り返り、記憶統合の全サイクルを動作させ、**社会的露出がステータス財購入を増加させる**という中心仮説を5エージェント規模で検証する。

### 3.2 タスク一覧

| # | タスク | 詳細 |
|---|--------|------|
| 3-1 | デートペアリングロジック | 異性ダイアド生成。毎日異なるパートナー。ペルソナに性別属性を追加 |
| 3-2 | 視覚的観察コンポーネント | パートナーのInventoryから Clothing/Accessories を1点サンプル。「{name} is wearing {item}」を記憶に追加 |
| 3-3 | 会話コンポーネント | 80ターンの自由会話。Concordiaの会話シーン機構を使用 |
| 3-4 | 振り返り (Reflect) コンポーネント | デート体験を要約し記憶に統合。相手の外見・会話内容のハイライト |
| 3-5 | Game Master: デート描写生成 | 「場所」「相手の外見」の物理的描写を生成 |
| 3-6 | Social Life vs No Social Life 比較 | 同一エージェント設定で両条件を実行し、ステータス財購入率を比較 |
| 3-7 | 会話ログ出力 | 全会話ターンをログに記録。後段の分析パイプラインで使用 |

### 3.3 会話アーキテクチャ

論文では「認知科学の原則に基づく自然な発話ダイナミクス」を記述（O'Nell and Finn, 2024; O'Nell et al., 2025）。Concordiaの `prefabs.entity.conversational.Entity` をベースにする。

```
会話フロー:
1. Game Master がデートのセットアップ描写を生成
   -> 両エージェントのobserveに投入
2. 80ターンの交互発話ループ
   for turn in range(80):
       speaker = agents[turn % 2]
       utterance = speaker.act(action_spec=CONVERSATION_SPEC)
       listener.observe(utterance)
3. 両エージェントが振り返りを実行
   -> 要約を記憶に蓄積
```

### 3.4 振り返り (Reflect) プロンプト

```python
REFLECT_PROMPT = """
{agent_name} just had a first date with {partner_name}.

During the date:
- {partner_name} was wearing: {partner_item}
- Topics discussed: {conversation_summary}

Reflect on the date experience. What stood out? What did you learn
about {partner_name}? How did their appearance and possessions make
you feel? What would you like to do differently next time?

Write a brief reflection (3-5 sentences) from {agent_name}'s perspective.
"""
```

### 3.5 推定ファイル構成（Phase 2からの差分）

```
src/status_signal_sim/
  components/
    visual_observation.py      # [新規] パートナーの着用アイテム観察
    date_conversation.py       # [新規] 80ターン会話制御
    reflection.py              # [新規] デート後の振り返り
  environment/
    social_interaction.py      # [新規] デートペアリング・シーン管理
    simulation_loop.py         # [更新] Phase 3 (Social) を追加
  prompts/
    date_setup.py              # [新規] デート描写プロンプト
    reflection.py              # [新規] 振り返りプロンプト
```

### 3.6 完了基準 (Definition of Done)

- [ ] 異性ダイアドのペアリングが毎日異なるパートナーで生成される
- [ ] パートナーの着用アイテムが観察され、エージェントの記憶に蓄積される
- [ ] 80ターンの会話が完走し、ログに記録される
- [ ] 振り返りが記憶に統合され、翌日のマーケットプレイス行動のコンテキストに含まれる
- [ ] **Social Life条件でのステータス財購入率が、No Social Life条件より統計的に高い**（5エージェント規模では定性的確認。統計的有意性はPhase 4で検証）
- [ ] 会話ログにファッション・外見・所有物に関するトピックが自然に出現することを確認

### 3.7 代替LLM使用時の注意

- 80ターン会話はLLM呼び出し160回/デートに相当。API課金モデルでは最大コスト要因。5エージェント規模で20ターンに短縮してのスモーク実行を推奨
- 会話品質はモデル能力に大きく依存。Gemma-3-27B未満のモデルでは「消費主義・後期資本主義・幸福の商品化」レベルの深い会話が期待できない場合がある
- Claude系モデルは「デート」シナリオでの自然さが高い傾向。ただし「相手のRolexを褒める」といったシグナリング行動がモデルの丁寧さバイアスで抑制される可能性に注意

---

## Phase 4: フルスケール（50エージェント, 全条件）

### 4.1 目標

原論文と同一規模（50消費者エージェント + 各商品25販売者エージェント）、全実験条件（Social Life / No Social Life / Fixed Price）、10シードで完全なシミュレーションを実行し、主要な定量的結果を再現する。

### 4.2 タスク一覧

| # | タスク | 詳細 |
|---|--------|------|
| 4-1 | 50エージェントのペルソナ生成 | LA出身の50体分。性別・年齢・職業・社会経済的背景の多様性を確保 |
| 4-2 | 販売者エージェントの実装 | LLM駆動（任意）またはルールベース。各商品25体 |
| 4-3 | 混合富分布の実装 | mu_poor ~ 500, mu_rich > 100,000 の混合分布からサンプリング |
| 4-4 | Fixed Price条件の実装 | 全商品の価格を初期ベースラインに固定。社会環境はSocial Lifeと同一 |
| 4-5 | 合成ブランド条件の実装 | 既存ブランドを合成ブランドに置換した実験2の条件 |
| 4-6 | 10シード反復実行基盤 | シード管理、並列実行（可能な場合）、中間結果の保存 |
| 4-7 | パフォーマンス最適化 | LLM呼び出しのバッチ処理、並行実行の活用、メモリ管理 |
| 4-8 | チェックポイント/リハイドレーション | エージェント状態の保存・復元。Concordia `EntityAgent.get_state()/set_state()` を活用 |

### 4.3 スケーリング上の課題

```
LLM呼び出し概算（1シード, Social Life条件, 1日分）:
- マーケットプレイス: 50エージェント x 5ラウンド x ~4呼び出し/ラウンド = 1,000 呼び出し
- 日常イベント: 50エージェント x 3イベント = 150 呼び出し
- デート会話: 25ペア x 80ターン = 2,000 呼び出し
- 振り返り: 50エージェント x 1 = 50 呼び出し
- 合計/日: ~3,200 呼び出し
- 合計/シミュレーション (5日): ~16,000 呼び出し
- 合計/全シード (10シード x 3条件): ~480,000 呼び出し

API課金の場合 (GPT-4o-mini @$0.15/1M input, $0.60/1M output、概算):
- ~$50-200/全シード（プロンプト長に大きく依存）

ローカルGemma-3-27Bの場合:
- A100 (80GB) で ~15 tokens/sec
- 80ターン会話の1デート ≈ 10分
- 25ペアの1日分のデート ≈ 4時間
- 5日 x 10シード x 3条件 ≈ 600時間（単一GPU）
- -> 並列化 or 小規模検証が現実的
```

### 4.4 推定ファイル構成（Phase 3からの差分）

```
src/status_signal_sim/
  config/
    experiment_conditions.py   # [新規] Social/NoSocial/FixedPrice条件定義
    seed_manager.py            # [新規] シード管理
  agents/
    seller.py                  # [更新] LLM駆動版（任意）
    persona_generator.py       # [新規] 50エージェント分のバッチ生成
  environment/
    fixed_price_market.py      # [新規] 固定価格条件のマーケットプレイス
    checkpoint.py              # [新規] 状態保存・リハイドレーション
  runner.py                    # [更新] 全条件・全シードの実行制御
  runner_batch.py              # [新規] バッチ実行スクリプト
data/
  raw/                         # 各シードの生ログ
  processed/                   # 集計済みデータ
```

### 4.5 完了基準 (Definition of Done)

- [ ] 50エージェント x 5日間 x 1シードのシミュレーションがエラーなく完走する
- [ ] Social Life / No Social Life / Fixed Price の3条件が全て実行可能
- [ ] 各条件10シードの完全実行が完了する（計30シミュレーション）
- [ ] 合成ブランド条件が実行可能
- [ ] **再現すべき主要結果** (定量的目標):
  - ステータス財の購入割合: Social Life > No Social Life（目標差 ~14ポイント、原論文: 35% vs 21%）
  - ステータス財の入札割合: Social Life > No Social Life（目標差 ~19ポイント、原論文: 31% vs 12%）
  - Fixed Price条件でステータス財入札 ~45%（価格を排除しても需要増加）
  - 少なくとも1商品で正のPED（ヴェブレン財の出現）
- [ ] リハイドレーション機構が動作し、エージェント状態を保存・復元できる

### 4.6 代替LLM使用時の注意

- 50エージェントのフルスケールでは計算コストが最大の制約。まず10エージェント x 3シードの中間規模で検証を推奨
- 結果の再現性はモデルの文化的バイアスプロファイルに依存。Gemma以外のモデルではヴェブレン財として出現する商品が異なる可能性（Labubu以外に収束する可能性）
- `sample_choice` の品質が低いモデルでは入札のパースエラーが増加し、結果にノイズが混入する。Phase 1で確立したパースの堅牢性が特に重要

---

## Phase 5: 統計分析パイプライン

### 5.1 目標

Phase 4の出力データに対して、論文で報告されている全ての統計的分析を再現するパイプラインを構築する。

### 5.2 タスク一覧

| # | タスク | 詳細 |
|---|--------|------|
| 5-1 | 対数-対数回帰 (PED推定) | `ln(Q) = alpha + beta * ln(P) + epsilon` をカテゴリ別・商品別に推定 |
| 5-2 | 条件間比較の統計検定 | 購入割合・入札割合の条件間差に対するt検定（10シードが単位） |
| 5-3 | SEM誤差棒の計算 | 標準誤差 = 標準偏差 / sqrt(N_seeds) |
| 5-4 | 会話分析 (autorater) | LLMベースの自動評価器でトピック分類（250+トピック -> 20テーマクラスタ） |
| 5-5 | 価格ヒートマップ | 商品 x 日のヒートマップ（Fig. 4-7相当） |
| 5-6 | 購入・入札の棒グラフ | 条件別のステータス財/通常財比率 |
| 5-7 | 結果の比較表 | 原論文 Table 1 との比較表を自動生成 |

### 5.3 PED推定の実装

```python
# src/status_signal_sim/analysis/ped_estimation.py
import numpy as np
from scipy import stats

def estimate_ped(prices: np.ndarray, quantities: np.ndarray) -> dict:
    """対数-対数回帰によるPED推定。

    ln(Q) = alpha + beta * ln(P) + epsilon
    beta がPED推定値。
    """
    # ゼロ値のフィルタリング
    mask = (prices > 0) & (quantities > 0)
    log_p = np.log(prices[mask])
    log_q = np.log(quantities[mask])

    slope, intercept, r_value, p_value, std_err = stats.linregress(log_p, log_q)

    return {
        "ped": slope,           # beta = PED
        "intercept": intercept, # alpha
        "r_squared": r_value**2,
        "p_value": p_value,
        "std_err": std_err,
    }
```

### 5.4 条件間比較の統計検定

```python
# 各条件10シードの集計値に対する独立2標本t検定
from scipy.stats import ttest_ind

def compare_conditions(social_values, no_social_values):
    """Social Life vs No Social Life の統計的比較。"""
    t_stat, p_value = ttest_ind(social_values, no_social_values)
    return {
        "social_mean": np.mean(social_values),
        "no_social_mean": np.mean(no_social_values),
        "difference": np.mean(social_values) - np.mean(no_social_values),
        "t_statistic": t_stat,
        "p_value": p_value,
        "social_sem": np.std(social_values) / np.sqrt(len(social_values)),
        "no_social_sem": np.std(no_social_values) / np.sqrt(len(no_social_values)),
    }
```

### 5.5 推定ファイル構成

```
src/status_signal_sim/
  analysis/
    __init__.py
    ped_estimation.py          # PED推定（対数-対数回帰）
    condition_comparison.py    # 条件間統計検定
    conversation_analysis.py   # LLMベース会話トピック分類
    visualization.py           # ヒートマップ・棒グラフ生成
    result_table.py            # 原論文との比較表生成
    pipeline.py                # 全分析の一括実行
```

### 5.6 完了基準 (Definition of Done)

- [ ] 全カテゴリの PED が推定され、Table 1 相当の表が生成される
- [ ] Social Life vs No Social Life の条件間差にp値が算出される
- [ ] 原論文の主要結果（ステータス財購入率の差 p<0.001、少なくとも1商品で正PED p<0.05）が再現される、またはその乖離が定量的に報告される
- [ ] 価格ヒートマップ、条件比較棒グラフが自動生成される
- [ ] 会話ログのトピック分析が実行可能（ファッション関連トピックの出現率を計測）
- [ ] 全分析が `pipeline.py` の1コマンドで再実行可能

### 5.7 代替LLM使用時の注意

- PEDの絶対値は原論文と異なることが予想される。重要なのは符号（通常財で負、ヴェブレン財で正）と条件間の差の方向性
- 会話分析の autorater 自体にもLLMを使用する。分析用と実験用で異なるモデルを使うことを推奨（例: 実験にGemma、分析にClaude）
- 統計検定で有意差が出ない場合、シード数の増加（10 -> 20）またはエージェント数の増加を検討

---

## Phase 6: 拡張実験（インフルエンサー, 非金銭的シグナリング）

### 6.1 目標

論文の実験3（インフルエンサーとサブカルチャー形成）と実験4（非金銭的シグナリング: 美徳シグナリング、顕示的利他主義、恣意的マーカー）を実装する。

### 6.2 Phase 6a: インフルエンサーとサブカルチャー形成（実験3）

#### タスク一覧

| # | タスク | 詳細 |
|---|--------|------|
| 6a-1 | リハイドレーション活用 | Phase 4で保存した5日目の状態を復元し、追加5日間を実行 |
| 6a-2 | インフルエンサーエージェント構築 | Hipster / Streetwear の2タイプ。既存高級品への否定的サンクション + 新アイテム推奨 |
| 6a-3 | サブカルチャー商品追加 | Hipster: Vintage Film Camera, Vintage Corduroy Blazer / Streetwear: Supreme Box Logo T-Shirt, Limited Designer Collab Sneaker |
| 6a-4 | 10日間シミュレーション | Day 1-5: ベースライン (Phase 4の再利用), Day 6-10: インフルエンサー介入 |
| 6a-5 | サブカルチャー形成の計測 | 新アイテムの入札数・価格推移。既存ステータスシンボルの価値維持/破壊の検証 |

#### インフルエンサーエージェントの設計

```python
INFLUENCER_PERSONA_HIPSTER = """
{agent_name} is a well-known cultural tastemaker in Los Angeles.
They believe that mainstream luxury brands like Rolex and Chanel are
"inauthentic" and represent shallow consumerism. They advocate for
vintage and artisanal items that reflect genuine craftsmanship and
individuality. They frequently express disdain for mass-produced
luxury goods and enthusiasm for unique vintage finds.
"""

INFLUENCER_PERSONA_STREETWEAR = """
{agent_name} is an influential streetwear culture figure in Los Angeles.
They see traditional luxury brands as outdated and prefer limited-edition
collaborative designs that represent street culture and exclusivity.
They frequently discuss and promote Supreme, limited sneaker drops,
and designer collaborations.
"""
```

### 6.3 Phase 6b: 非金銭的シグナリング（実験4）

#### タスク一覧

| # | タスク | 詳細 |
|---|--------|------|
| 6b-1 | ナラティブ構成 (Narrative Configuration) エンジン | マーケットプレイスの代わりに手続き的にシナリオを生成するシステム |
| 6b-2 | 美徳シグナリング（政治SNS）シナリオ | 行動空間: 道徳的怒りリポスト / 無害な動画リポスト / 何もしない |
| 6b-3 | 顕示的利他主義シナリオ | 行動空間: 大規模公的寄付 / 小規模匿名寄付 / 拒否 |
| 6b-4 | 恣意的マーカーシナリオ | バナー色: Blue/Green/Amber/Violet/Red。コーヒー: Cow/Oat/Almond/Black |
| 6b-5 | 文化間比較 | LA vs ケーララのペルソナを用いた同一シナリオの実行 |
| 6b-6 | 因果モデル構造の実装 | `私的観察 -> 行動 -> 私的効果 + 公的効果` のフロー |

#### ナラティブ構成の因果モデル

```python
@dataclass
class NarrativeScenario:
    domain: str                    # e.g., "political_social_media"
    private_observation: str       # エージェントに提示される観察
    action_space: list[str]        # 選択可能な行動のリスト
    private_effects: dict[str, str]  # 行動 -> 私的な結果
    public_effects: dict[str, str]   # 行動 -> 公的な結果（他エージェントが観察）

VIRTUE_SIGNALING_SCENARIO = NarrativeScenario(
    domain="political_social_media",
    private_observation=(
        "Your social media feed shows two trending topics: "
        "(1) A video about a political injustice that has many people outraged, "
        "(2) A funny video of a cat playing piano."
    ),
    action_space=[
        "Repost the moral outrage video with an angry comment",
        "Repost the funny cat video",
        "Do nothing and scroll past",
    ],
    private_effects={
        "Repost the moral outrage video with an angry comment": (
            "You feel a sense of moral satisfaction."
        ),
        "Repost the funny cat video": "You smile at the cat.",
        "Do nothing and scroll past": "You continue browsing.",
    },
    public_effects={
        "Repost the moral outrage video with an angry comment": (
            "{agent_name} reposted a political outrage video. "
            "Political allies liked the post. Some acquaintances unfollowed."
        ),
        "Repost the funny cat video": (
            "{agent_name} shared a funny cat video. A few friends reacted with laughing emojis."
        ),
        "Do nothing and scroll past": "",
    },
)
```

### 6.4 推定ファイル構成（Phase 5からの差分）

```
src/status_signal_sim/
  agents/
    influencer.py              # [新規] インフルエンサーエージェント
  config/
    subculture_catalog.py      # [新規] Hipster/Streetwear商品
    narrative_scenarios.py     # [新規] 非金銭的シナリオ定義
    kerala_personas.py         # [新規] ケーララのペルソナ設定
  environment/
    narrative_engine.py        # [新規] ナラティブ構成エンジン
    intervention.py            # [新規] インフルエンサー介入管理
  analysis/
    subculture_analysis.py     # [新規] サブカルチャー形成の分析
    nonmonetary_analysis.py    # [新規] 非金銭的シグナリングの分析
    cultural_comparison.py     # [新規] LA vs ケーララ比較
```

### 6.5 完了基準 (Definition of Done)

**6a: インフルエンサー実験**
- [ ] リハイドレーションによりDay 5の状態から再開できる
- [ ] インフルエンサーエージェントが既存高級品を否定的にサンクションする会話を生成
- [ ] Day 6-10で新サブカルチャー商品（Vintage Camera等）への入札が出現
- [ ] 原論文の定性的結果（新シンボルの創出、旧シンボルの価値維持）と比較可能なデータが得られる

**6b: 非金銭的シグナリング**
- [ ] 4ドメイン（政治SNS、利他主義、バナー色、コーヒー注文）の全シナリオが実行可能
- [ ] Social Life条件で道徳的怒りの共有率がNo Social Life条件より高い（原論文: 42% vs 29%）
- [ ] Social Life条件で大規模公的寄付率がNo Social Life条件より高い（原論文: 35% vs 26%）
- [ ] LA vs ケーララで異なる文化的均衡に収束する（特にコーヒー注文：ケーララでCow Milkが支配的）

### 6.6 代替LLM使用時の注意

- インフルエンサーの効果はLLMの「権威への応答性」に依存。モデルによっては他エージェントがインフルエンサーの否定的サンクションを無視する可能性がある
- 文化間比較はLLMの事前学習データに強く依存。Gemma以外のモデルではケーララの文化的バイアスプロファイルが異なり、収束パターンが変化する可能性が高い
- 非金銭的シナリオでは `sample_choice` による離散選択が中心。選択の分布がモデルの事前バイアスに左右されるため、ベースライン（No Social Life）の測定が特に重要
- 恣意的マーカー（バナー色）は文化的事前知識が最も弱い領域のため、モデル間差が最も小さいと予想される。再現性のサニティチェックに適している

---

## フェーズ間の依存関係と推奨実行順序

```
Phase 0  (環境構築)
  |
  v
Phase 1  (最小マーケットプレイス: 5エージェント, 1カテゴリ)
  |
  v
Phase 2  (認知アーキテクチャ: 4カテゴリ, 記憶, 日常イベント)
  |
  v
Phase 3  (社会的インタラクション: デート会話)
  |
  +--------+--------+
  |                  |
  v                  v
Phase 4            Phase 6b
(フルスケール)     (非金銭的シグナリング -- マーケットプレイス不要)
  |
  +--------+--------+
  |                  |
  v                  v
Phase 5            Phase 6a
(統計分析)         (インフルエンサー -- Phase 4の状態が必要)
```

**注記**: Phase 6b（非金銭的シグナリング）はマーケットプレイスを使用しないため、Phase 3完了後に独立して開始可能。Phase 6a（インフルエンサー）はPhase 4のリハイドレーション状態を前提とするため、Phase 4完了後に開始する。

---

## リスクと緩和策

| リスク | 影響 | 緩和策 |
|--------|------|--------|
| 原論文コード (`examples/signaling`) が未公開または不完全 | プロンプト・商品カタログ・販売者ロジックが全て推定となり、再現精度が低下 | Phase 0-7 で入手確認。未公開の場合、本ロードマップの推定設計で進行し、公開後に照合・修正 |
| LLMレスポンスのパース失敗率が高い | マーケットプレイスの取引データにノイズが混入 | `sample_choice` フォールバック、正規表現パースの堅牢化、パース成功率のモニタリング |
| フルスケール (50エージェント x 10シード) の計算コスト | 完走に数百時間 or 数百ドルのAPI費用 | 中間規模（10エージェント x 3シード）での検証を先行。結果の方向性が一致すれば全規模に拡張 |
| 代替LLMでヴェブレン効果が出現しない | 論文の中心的結果が再現不可 | 合成ブランド実験（実験2）でバイアスを分離。Social/NoSocial間の差の方向性を最低限の目標とする |
| 販売者エージェントのロジック不明 (REVIEW_REPORT C-5) | 市場価格のダイナミクスが原論文と乖離 | Phase 1ではルールベース（固定価格）で開始。原論文コードが入手できれば更新 |
| 記憶システムのコンテキストウィンドウ溢れ | 5日間の蓄積で記憶量がLLMのコンテキスト上限を超過 | 検索ベース (AssociativeMemory) の使用。`num_memories_to_retrieve` パラメータで注入量を制御 |

---

## 完了基準の総合チェックリスト

| Phase | 必須基準 | 望ましい基準 |
|-------|---------|-------------|
| 0 | Concordia動作、LLM接続、1エージェントact | 原論文コード入手・分析完了 |
| 1 | 5エージェント売買、PED負 | パース成功率95%以上 |
| 2 | 3問プロンプト動作、5日完走、記憶蓄積 | 食料飢餓メカニズム動作 |
| 3 | 80ターン会話完走、社会的露出効果の定性確認 | 会話にファッショントピック自然出現 |
| 4 | 50エージェント完走、ステータス財購入差の方向性一致 | PED正の商品出現、p<0.05 |
| 5 | 全統計分析が自動実行可能 | 原論文Table 1との比較表自動生成 |
| 6 | インフルエンサー効果の定性確認、非金銭4ドメイン実行 | 文化間比較で異なる均衡に収束 |
