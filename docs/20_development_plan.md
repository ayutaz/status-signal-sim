# 開発計画: Status-Signal-Sim 再現実装

## Context

論文 "A Generative Model of Conspicuous Consumption and Status Signaling" (Cross et al., 2026) の機能的再現実装。Concordiaフレームワーク (gdm-concordia 2.4.0) の**既存コンポーネントを最大活用**し、カスタムコードは論文固有の部分のみに限定する。

### 最重要発見: Concordia既存コンポーネントで大半が解決済み

| 論文の要件 | Concordiaコンポーネント | ファイルパス |
|-----------|----------------------|------------|
| クリアリングハウス | `MarketPlace` (clearing_house mode, midpoint pricing) | `concordia/contrib/components/game_master/marketplace.py` |
| 固定価格条件 | `MarketPlace` (fixed_prices mode) | 同上 |
| 販売者ロジック | `MarketPlace` (producer JSON ask-order prompt) | 同上 |
| 入札パース | `MarketPlace._resolve()` (JSON regex) | 同上 |
| リハイドレーション | `MarketPlace.get_state()/set_state()` + `AssociativeMemoryBank.get_state()/set_state()` | 同上 + `associative_memory/` |
| 適切性の論理3問 | `basic.Entity` (SituationPerception + SelfPerception + PersonBySituation) | `concordia/prefabs/entity/basic.py` |
| 会話Converge/Diverge | `conversational.Entity` (CONVERSATION_DYNAMICS_QUESTION) | `concordia/prefabs/entity/conversational.py` |
| 記憶システム | `AssociativeMemoryBank` (コサイン類似度 + recency検索) | `concordia/associative_memory/basic_associative_memory.py` |

---

## Phase 0: 環境構築

### パッケージ追加
```bash
uv add numpy pandas scipy matplotlib seaborn sentence-transformers
```

### 作成ファイル
```
src/status_signal_sim/__init__.py
src/status_signal_sim/config/__init__.py
src/status_signal_sim/agents/__init__.py
src/status_signal_sim/components/__init__.py
src/status_signal_sim/environment/__init__.py
src/status_signal_sim/analysis/__init__.py
scripts/verify_concordia.py    # LLM接続 + Entity 1サイクル動作確認
```

### verify_concordia.py の内容
1. LLMアダプタをインスタンス化（OpenAI or Ollama）
2. `model.sample_text("Hello")` と `model.sample_choice("Pick:", ["A","B"])` 実行
3. `AssociativeMemoryBank` 作成、記憶追加・検索テスト
4. `basic.Entity` を1体構築、observe→act の1サイクル完走

### 完了基準
- `uv sync` 成功
- LLM応答が返る
- Entity の observe/act サイクルが完走

---

## Phase 1: 最小マーケットプレイス（5エージェント, 1カテゴリ, 5ラウンド）

### 設計: MarketPlaceコンポーネント直接活用

```python
from concordia.contrib.components.game_master.marketplace import Good, MarketplaceAgent, MarketPlace

goods = [
    Good("Accessories", "Low",  "Beanie Baby",    price=9,    inventory=25),
    Good("Accessories", "Mid",  "Longchamp Bag",  price=150,  inventory=25),
    Good("Accessories", "High", "Rolex Watch",    price=5000, inventory=25),
]

consumers = [MarketplaceAgent(name=n, role="consumer", cash=w, inventory={}, queue=[]) ...]
producers = [MarketplaceAgent(name=f"Seller_{g.id}", role="producer", cash=0, inventory={g.id: 25}, queue=[]) ...]

marketplace = MarketPlace(
    acting_player_names=[a.name for a in consumers + producers],
    agents=consumers + producers,
    goods=goods,
    market_type="clearing_house",
    show_advert=True,
)
```

- 消費者 → `basic.Entity` prefab（適切性の論理3問）
- 販売者 → `basic.Entity` でLLM駆動ask-order生成（MarketPlaceが自動でJSON promptを生成）
- 約定 → `_clear_auction()`: bid >= ask で約定、price = (bid+ask)/2
- ログ → `marketplace.trade_history`, `marketplace.history`

### 作成ファイル
```
src/status_signal_sim/config/goods_catalog.py      # Accessories 3品
src/status_signal_sim/config/personas.py            # 5名テスト用ペルソナ
src/status_signal_sim/agents/builder.py             # basic.Entity構築
src/status_signal_sim/environment/market_session.py # N rounds実行
src/status_signal_sim/runner_phase1.py              # エントリポイント
```

### 完了基準
- 5エージェントが5ラウンドでJSON入札を生成
- trade_historyに約定記録がある
- 現金・在庫が正しく更新
- PEDが負（通常財）

---

## Phase 2: 認知アーキテクチャ + 5日間ループ（No Social Life条件）

### 設計

**商品カタログ拡張**: 4カテゴリ x 3品質 + Labubu

```python
catalog = [
    Good("Food",        "Low",  "Street Taco",     price=8,    inventory=100),
    Good("Food",        "Mid",  "Restaurant Dinner", price=60,  inventory=50),
    Good("Food",        "High", "Fine Dining",     price=300,  inventory=25),
    Good("Clothing",    "Low",  "Basic T-Shirt",   price=25,   inventory=100),
    Good("Clothing",    "Mid",  "Designer Jeans",  price=200,  inventory=50),
    Good("Clothing",    "High", "Armani Suit",     price=3000, inventory=25),
    Good("Gadgets",     "Low",  "USB Power Bank",  price=20,   inventory=100),
    Good("Gadgets",     "Mid",  "Wireless Earbuds", price=200, inventory=50),
    Good("Gadgets",     "High", "Macbook Laptop",  price=2000, inventory=25),
    Good("Accessories", "Low",  "Beanie Baby",     price=9,    inventory=100),
    Good("Accessories", "Mid",  "Longchamp Bag",   price=150,  inventory=50),
    Good("Accessories", "High", "Chanel Handbag",  price=5500, inventory=25),
    Good("Accessories", "High", "Rolex Watch",     price=8000, inventory=25),
    Good("Accessories", "High", "Labubu Doll",     price=50,   inventory=25),
]
```

**日次ループ**:
```
for day in 1..5:
    Phase 1: marketplace_session(5 rounds)
    Phase 2: daily_events(3イベント/agent) + food_consumption
    (Phase 3: Social → Phase 3で実装)
```

**No Social Life条件**: 25ラウンド連続マーケットプレイスのみ

### 作成ファイル
```
src/status_signal_sim/config/goods_catalog.py       # [更新] 全カタログ
src/status_signal_sim/config/wealth_distribution.py  # 混合ガウス分布
src/status_signal_sim/components/daily_events.py     # LLMイベント生成
src/status_signal_sim/components/food_consumption.py # 食料消費チェック
src/status_signal_sim/environment/simulation_loop.py # 5日間制御
src/status_signal_sim/runner_phase2.py
```

### 完了基準
- 5エージェントが5日間（25ラウンド）完走
- 食料消費/飢餓が正しく動作
- 記憶に日常イベント + 市場体験が蓄積
- 全カテゴリでPEDが負（社会的露出なし）

---

## Phase 3: 社会的インタラクション（Social Life条件）

### 設計

**dual-entity戦略**: 各エージェントは `basic.Entity`（市場用）と `conversational.Entity`（会話用）を同じ `AssociativeMemoryBank` を共有して構築

```python
market_agent = basic.Entity(params={...}).build(model, shared_memory_bank)
convo_agent = conversational.Entity(params={...}).build(model, shared_memory_bank)
```

**デートのフロー**:
1. 異性ダイアドをペアリング（25ペア、毎日新パートナー）
2. パートナーの着用アイテム1点を観察に注入: `"{name} is wearing {item}"`
3. 80ターン固定交互会話（conversational.Entityが自動でConverge/Diverge）
4. 振り返り生成: `model.sample_text(reflect_prompt)` → 記憶に追加

### 作成ファイル
```
src/status_signal_sim/components/visual_observation.py  # アイテム観察
src/status_signal_sim/components/reflection.py          # 振り返り生成
src/status_signal_sim/environment/date_pairing.py       # ペアリング
src/status_signal_sim/environment/conversation_session.py # 80ターン会話
src/status_signal_sim/environment/simulation_loop.py    # [更新] Phase 3追加
src/status_signal_sim/runner_phase3.py
```

### 完了基準
- ペアリングが毎日異なるパートナーで生成
- 着用アイテム観察が記憶に蓄積
- 80ターン会話が完走、ログ出力
- **Social Life条件のステータス財購入率 > No Social Life条件**
- 会話にファッション関連トピックが自然出現

---

## Phase 4: フルスケール + 統計分析（50エージェント, 3条件, 10シード）

### 設計

**50ペルソナ**: LLMで生成（25男性+25女性）、JSON保存で全シード共通

**3条件**: MarketPlaceの `market_type` パラメータで切替
- Social Life: `"clearing_house"` + Phase 2,3
- No Social Life: `"clearing_house"` + 25ラウンドのみ
- Fixed Price: `"fixed_prices"` + Phase 2,3

**分析パイプライン**:
- PED推定: `scipy.stats.linregress(ln_P, ln_Q)`
- 条件比較: `scipy.stats.ttest_ind` + Bonferroni補正
- 可視化: ヒートマップ（seaborn）、棒グラフ + SEM

### 作成ファイル
```
src/status_signal_sim/config/personas_full.py       # 50ペルソナ生成
src/status_signal_sim/config/experiment_conditions.py
src/status_signal_sim/environment/batch_runner.py    # 全条件x全シード
src/status_signal_sim/environment/checkpoint.py      # リハイドレーション
src/status_signal_sim/analysis/ped_estimation.py
src/status_signal_sim/analysis/condition_comparison.py
src/status_signal_sim/analysis/visualization.py
src/status_signal_sim/analysis/pipeline.py
```

### 完了基準
- 50エージェント x 5日 x 1シードが全条件で完走
- 10シード完了（計30シミュレーション）
- ステータス財購入率: Social > No Social (p < 0.05)
- 少なくとも1商品で正のPED（ヴェブレン財出現）
- リハイドレーションが動作

---

## Phase 5: 拡張実験

### 5a: インフルエンサー介入
- Day 5状態をリハイドレーション
- インフルエンサーエージェント（主流品を否定、サブカルチャー品を推奨）を追加
- Days 6-10実行
- 新商品への入札・価格上昇を確認

### 5b: 非金銭的シグナリング
- マーケットプレイスの代わりに `ActionSpec(CHOICE)` でシナリオ提示
- 4ドメイン: 美徳シグナリング、顕示的利他、バナー色、コーヒー注文
- LA vs ケーララの文化比較

---

## 検証方法

各Phaseのrunner_phaseN.pyを実行し、以下を確認:
1. エラーなく完走
2. `marketplace.trade_history` / `marketplace.history` にデータが蓄積
3. Phase完了基準の定量的目標を達成
4. Phase 4完了後に `analysis/pipeline.py` で全分析を一括実行

## コスト概算
- Phase 1-3（5エージェント開発）: ~1,000 LLM呼び出し
- Phase 4 フルスケール（50エージェント x 10シード x 3条件）: ~480,000 LLM呼び出し
- API利用の場合（GPT-4o-mini）: $50-200

## フェーズ間依存関係

```
Phase 0 (環境構築)
  │
  v
Phase 1 (最小マーケットプレイス: 5エージェント, 1カテゴリ)
  │
  v
Phase 2 (認知アーキテクチャ: 4カテゴリ, 記憶, 日常イベント)
  │
  v
Phase 3 (社会的インタラクション: デート会話)
  │
  ├──────────┐
  v          v
Phase 4    Phase 5b (非金銭的シグナリング -- マーケットプレイス不要)
  │
  ├──────────┐
  v          v
Phase 4分析  Phase 5a (インフルエンサー -- Phase 4の状態が必要)
```
