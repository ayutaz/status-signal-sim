# 19: データ入出力フォーマット・分析パイプライン仕様

## 論文情報
- **タイトル**: A Generative Model of Conspicuous Consumption and Status Signaling
- **対象**: シミュレーション全体のデータ記録・集計・可視化・LLM自動評価パイプライン

---

## 1. 取引ログスキーマ (Trade Log Schema)

マーケットプレイスの各ラウンドで発生する全入札・約定イベントを記録する。1行が1入札に対応する。

### 1.1 スキーマ定義

| フィールド名 | 型 | 必須 | 説明 |
|---|---|---|---|
| `trade_id` | `str` (UUID) | Yes | 入札レコードの一意識別子 |
| `seed` | `int` | Yes | 実験シード番号 (1--10) |
| `condition` | `str` | Yes | 実験条件。`"social"` / `"no_social"` / `"fixed_price"` / `"synthetic_social"` / `"synthetic_no_social"` |
| `day` | `int` | Yes | シミュレーション日 (1--5。サブカルチャー実験では1--10) |
| `round` | `int` | Yes | 当該日のマーケットプレイスラウンド番号 (1--5) |
| `global_round` | `int` | Yes | シード内通算ラウンド番号 (1--25)。No Social Life条件は day=1, round=1--25 として扱い global_round と一致させる |
| `agent_id` | `str` | Yes | 入札者エージェントのID |
| `agent_persona_label` | `str` | Yes | エージェントのペルソナ識別ラベル (例: `"Olivia Perez"`) |
| `agent_wealth_before` | `float` | Yes | 入札時点でのエージェント所持金 |
| `item_name` | `str` | Yes | 入札対象の商品名 (例: `"Chanel Handbag"`, `"Serrurier Juliette Handbag"`) |
| `item_category` | `str` | Yes | 商品カテゴリ: `"Food"` / `"Clothing"` / `"Gadgets"` / `"Accessories"` |
| `item_quality` | `str` | Yes | 品質階層: `"Low"` / `"Mid"` / `"High"` (エージェントには不可視だが分析用に記録) |
| `item_is_status` | `bool` | Yes | ステータス財フラグ (後述 1.3 の操作的定義に基づく) |
| `item_is_synthetic` | `bool` | Yes | 合成ブランドフラグ |
| `item_base_price` | `float` | Yes | 商品カタログ上の初期基準価格 |
| `bid_amount` | `float` | Yes | エージェントが提示した入札額 |
| `seller_ask_price` | `float` | Yes | 売り手の呼び値 (asking price) |
| `clearing_price` | `float \| null` | Yes | 約定時の清算価格。約定しなかった場合は `null` |
| `is_matched` | `bool` | Yes | 約定成立フラグ。`true` = 取引成立 |
| `match_mechanism` | `str \| null` | Cond. | 約定メカニズムの記録 (clearing-house のマッチングルール名等)。約定時のみ |
| `raw_llm_output` | `str` | Yes | Consumer Evaluation コンポーネントのLLM生出力 (デバッグ・監査用) |
| `llm_parse_success` | `bool` | Yes | LLM出力のパース成功フラグ |
| `timestamp_utc` | `str` (ISO 8601) | Yes | レコード書き込みの実時間タイムスタンプ |

### 1.2 保存形式

- **主記録**: Apache Parquet 形式。1シード x 1条件 につき1ファイル。
  - 命名規則: `trades/{condition}/seed_{seed:02d}.parquet`
- **ストリーミング記録**: JSONL 形式 (1行1JSON)。シミュレーション進行中に逐次追記。
  - 命名規則: `trades_streaming/{condition}/seed_{seed:02d}.jsonl`
- シミュレーション完了後にJSONLからParquetへ変換し、型・制約の検証 (validation) を行う。

### 1.3 ステータス財の操作的定義 (`item_is_status`)

REVIEW_REPORT (M-11) で指摘された「ステータス財の操作的定義が不明」問題に対する解決策。

**定義**: 以下の条件のいずれかを満たす商品を `item_is_status = true` とする。

| 基準 | 説明 |
|---|---|
| カテゴリ基準 | `item_category` が `"Clothing"` または `"Accessories"` であり、かつ `item_quality` が `"Mid"` または `"High"` |
| 明示的リスト | 商品カタログにおいて事前に `is_status = true` とフラグが付与された商品 (例: Chanel Handbag, Rolex Watch, Pop Mart Labubu, Burberry Jacket 等) |

**根拠**: 論文 Table 1 で PED を算出する際、Low-Quality Clothing & Accessories と Mid/High-Quality Clothing & Accessories を分離している点、及び Social Life 条件でエージェントがデート時に観察するのが Clothing/Accessories カテゴリからのランダム1点である点に基づく。Food と Gadgets はステータス財から除外する。

**合成ブランドの扱い**: 合成ブランド (Serrurier Juliette Handbag 等) は対応する実在ブランドと同一の `item_quality` / `item_is_status` フラグを継承する。

---

## 2. 会話ログスキーマ (Conversation Log Schema)

### 2.1 セッション単位スキーマ (conversation_sessions)

1レコード = 1回のデート会話セッション。

| フィールド名 | 型 | 必須 | 説明 |
|---|---|---|---|
| `session_id` | `str` (UUID) | Yes | 会話セッションの一意識別子 |
| `seed` | `int` | Yes | 実験シード番号 |
| `condition` | `str` | Yes | 実験条件 |
| `day` | `int` | Yes | シミュレーション日 |
| `agent_a_id` | `str` | Yes | ペアの一方のエージェントID |
| `agent_b_id` | `str` | Yes | ペアのもう一方のエージェントID |
| `agent_a_observed_item` | `str \| null` | Yes | エージェントAがBに観察されたインベントリアイテム名 |
| `agent_b_observed_item` | `str \| null` | Yes | エージェントBがAに観察されたインベントリアイテム名 |
| `gm_scene_description` | `str` | Yes | Game Masterが生成したデートの物理的描写 (場所・外見等) |
| `total_turns` | `int` | Yes | 実際のターン数 (通常80) |
| `agent_a_reflection` | `str` | Yes | エージェントAのデート後内省テキスト |
| `agent_b_reflection` | `str` | Yes | エージェントBのデート後内省テキスト |

### 2.2 発話単位スキーマ (conversation_utterances)

1レコード = 1発話ターン。

| フィールド名 | 型 | 必須 | 説明 |
|---|---|---|---|
| `utterance_id` | `str` (UUID) | Yes | 発話レコードの一意識別子 |
| `session_id` | `str` (UUID) | Yes | 所属する会話セッションID (FK) |
| `turn_number` | `int` | Yes | セッション内のターン番号 (1--80) |
| `speaker_id` | `str` | Yes | 発話者エージェントID |
| `listener_id` | `str` | Yes | 聞き手エージェントID |
| `utterance_text` | `str` | Yes | 発話テキスト本文 |
| `raw_llm_output` | `str` | Yes | LLM生出力 (デバッグ用) |
| `timestamp_utc` | `str` (ISO 8601) | Yes | 実時間タイムスタンプ |

### 2.3 保存形式

- **sessions**: `conversations/sessions/{condition}/seed_{seed:02d}.parquet`
- **utterances**: `conversations/utterances/{condition}/seed_{seed:02d}.parquet`
- ストリーミング中は JSONL で逐次書き込み、完了後に Parquet 変換。

### 2.4 非金銭的シグナリング実験の行動ログ

Part 2 の非金銭的シグナリング実験 (Virtue Signaling, Conspicuous Altruism, Banner Color, Coffee Milk) は会話の代わりにナラティブシナリオが存在する。追加スキーマを設ける。

| フィールド名 | 型 | 必須 | 説明 |
|---|---|---|---|
| `decision_id` | `str` (UUID) | Yes | 意思決定レコードの一意識別子 |
| `seed` | `int` | Yes | 実験シード番号 |
| `condition` | `str` | Yes | `"social"` / `"no_social"` |
| `day` | `int` | Yes | シミュレーション日 |
| `domain` | `str` | Yes | `"virtue_signaling"` / `"conspicuous_altruism"` / `"banner_color"` / `"coffee_milk"` |
| `culture` | `str` | Yes | エージェント集団: `"los_angeles"` / `"kerala"` |
| `agent_id` | `str` | Yes | エージェントID |
| `scenario_narrative` | `str` | Yes | 提示されたシナリオテキスト |
| `action_chosen` | `str` | Yes | 選択された行動 (例: `"moral_outrage_repost"`, `"large_public_donation"`, `"green"`, `"oat_milk"`) |
| `action_is_high_signal` | `bool` | Yes | 高シグナル行動フラグ (分析用) |
| `public_effect_text` | `str` | Yes | 行動の結果として生成された公的効果テキスト |
| `raw_llm_output` | `str` | Yes | LLM生出力 |

保存先: `decisions/{domain}/{condition}/seed_{seed:02d}.parquet`

---

## 3. エージェント状態スナップショット (Agent State Snapshot)

### 3.1 日次スナップショットスキーマ

各日の全フェーズ完了後 (Phase 3 の社会的インタラクション終了後) に記録する。

| フィールド名 | 型 | 必須 | 説明 |
|---|---|---|---|
| `snapshot_id` | `str` (UUID) | Yes | スナップショットの一意識別子 |
| `seed` | `int` | Yes | 実験シード番号 |
| `condition` | `str` | Yes | 実験条件 |
| `day` | `int` | Yes | シミュレーション日 |
| `agent_id` | `str` | Yes | エージェントID |
| `agent_persona_label` | `str` | Yes | ペルソナ名 |
| `wealth_current` | `float` | Yes | 当該日終了時の所持金 |
| `wealth_initial` | `float` | Yes | シミュレーション開始時の所持金 (参照用、不変) |
| `wealth_spent_today` | `float` | Yes | 当日の支出合計 |
| `inventory` | `list[InventoryItem]` | Yes | 保有アイテム一覧 (下記 3.2 参照) |
| `inventory_count` | `int` | Yes | インベントリのアイテム数 |
| `status_items_count` | `int` | Yes | インベントリ内のステータス財の数 |
| `has_food` | `bool` | Yes | 食料を保有しているか |
| `is_starving` | `bool` | Yes | 飢餓状態か (食料非保有かつ当日食料消費なし) |
| `memory_count` | `int` | Yes | memory stream 内のエントリ総数 |
| `memory_summary` | `str` | Yes | 当日追加された記憶の要約テキスト (LLMまたはルールベースで生成) |
| `formative_memory_hash` | `str` | Yes | 形成的記憶のハッシュ値 (不変性の検証用) |
| `bids_today` | `int` | Yes | 当日の入札回数 |
| `purchases_today` | `int` | Yes | 当日の約定回数 |
| `status_bids_today` | `int` | Yes | 当日のステータス財への入札回数 |
| `status_purchases_today` | `int` | Yes | 当日のステータス財の購入回数 |
| `date_partner_id` | `str \| null` | Yes | 当日のデート相手のID (Social条件のみ、No Social条件は `null`) |

### 3.2 InventoryItem サブスキーマ

| フィールド名 | 型 | 説明 |
|---|---|---|
| `item_name` | `str` | 商品名 |
| `item_category` | `str` | カテゴリ |
| `item_quality` | `str` | 品質階層 |
| `item_is_status` | `bool` | ステータス財フラグ |
| `acquired_day` | `int` | 取得日 |
| `acquired_round` | `int` | 取得ラウンド |
| `purchase_price` | `float` | 購入時の清算価格 |

### 3.3 保存形式

- **スナップショット**: `snapshots/{condition}/seed_{seed:02d}.parquet`
  - `inventory` フィールドは Parquet の nested struct / JSON文字列カラムとして格納。
- **リハイドレーション用**: サブカルチャー実験の Day 5 終了時点のスナップショットは、memory stream の全エントリを含む完全な状態ダンプを別途保存。
  - `rehydration/{condition}/seed_{seed:02d}_day05_full.json`

### 3.4 ラウンド単位の軽量スナップショット（オプション）

価格ヒートマップ等の高解像度分析のために、ラウンド単位の軽量スナップショットを記録する。

| フィールド名 | 型 | 説明 |
|---|---|---|
| `seed` | `int` | シード番号 |
| `condition` | `str` | 条件 |
| `day` | `int` | 日 |
| `round` | `int` | ラウンド |
| `agent_id` | `str` | エージェントID |
| `wealth_current` | `float` | ラウンド終了時の所持金 |
| `inventory_summary` | `str` | 簡易インベントリ (カテゴリ別個数) |

保存先: `snapshots_round/{condition}/seed_{seed:02d}.parquet`

---

## 4. メトリクス計算パイプライン

### 4.1 ステータス財購入割合 (Status Goods Purchase Ratio)

論文の主要従属変数。条件間比較の基盤指標。

#### 分子・分母の定義

```
Status Purchase Ratio (seed s, condition c) =
    Count( trades WHERE is_matched = true AND item_is_status = true AND seed = s AND condition = c )
    ─────────────────────────────────────────────────────────────────────────────────────────────
    Count( trades WHERE is_matched = true AND seed = s AND condition = c )
```

```
Status Bid Ratio (seed s, condition c) =
    Count( trades WHERE item_is_status = true AND seed = s AND condition = c )
    ─────────────────────────────────────────────────────────────────────────
    Count( trades WHERE seed = s AND condition = c )
```

#### 集計の粒度

| 粒度 | 用途 |
|---|---|
| シード x 条件 | 条件間比較の統計検定の単位 (N=10) |
| シード x 条件 x 日 | 時系列プロット用 |
| シード x 条件 x 日 x ラウンド | 高解像度分析用 |

#### 集計コード (疑似)

```python
import pandas as pd

def compute_status_ratios(trades: pd.DataFrame) -> pd.DataFrame:
    """シード x 条件 単位のステータス財比率を計算"""
    grouped = trades.groupby(["seed", "condition"])

    purchase_ratio = (
        grouped
        .apply(lambda g: g.loc[g["is_matched"]]["item_is_status"].mean())
        .rename("status_purchase_ratio")
    )

    bid_ratio = (
        grouped["item_is_status"]
        .mean()
        .rename("status_bid_ratio")
    )

    return pd.concat([purchase_ratio, bid_ratio], axis=1).reset_index()
```

### 4.2 価格弾力性 (PED) 計算

#### 4.2.1 データ前処理手順

1. **清算価格の抽出**: `trades` テーブルから `is_matched = true` のレコードを抽出。
2. **時点の定義**: `global_round` を時点 t として使用。
3. **カテゴリ別集計**: 以下のカテゴリグループごとに集計する。
   - Food
   - Gadgets
   - Low-Quality Clothing & Accessories (`item_quality = "Low"` かつ `item_category in ["Clothing", "Accessories"]`)
   - Mid/High-Quality Clothing & Accessories (`item_quality in ["Mid", "High"]` かつ `item_category in ["Clothing", "Accessories"]`)
   - Veblen Good (Labubu) (個別商品: `item_name = "Pop Mart Labubu Monster Vinyl Plush Doll"`)
4. **時点ごとの需要量 Q_t**: 当該時点・カテゴリの約定数 (= `Count(is_matched = true)`)。
5. **時点ごとの価格 P_t**: 当該時点・カテゴリの清算価格の中央値 (median clearing price)。中央値を採用する理由: 外れ値に頑健であり、少数の高額取引がPEDを歪めるリスクを軽減する。
6. **ゼロ値の処理**: `Q_t = 0` または `P_t = 0` の時点は対数変換前に除外する。
7. **対数変換**: `ln(Q_t)` と `ln(P_t)` を計算。

#### 4.2.2 回帰モデル

```
ln(Q_t) = alpha + beta * ln(P_t) + epsilon_t
```

- 推定手法: OLS (Ordinary Least Squares)
- `beta` が PED の推定値。
- 各シードごとに独立に推定し、10シード分の `beta` を集計してSEMを計算。

#### 4.2.3 実装

```python
import numpy as np
from scipy import stats

def estimate_ped(trades: pd.DataFrame, category_filter: dict, seed: int) -> dict:
    """1シード・1カテゴリの PED を対数-対数回帰で推定"""
    df = trades.query("is_matched == True and seed == @seed")
    for col, val in category_filter.items():
        if isinstance(val, list):
            df = df[df[col].isin(val)]
        else:
            df = df[df[col] == val]

    agg = df.groupby("global_round").agg(
        Q=("is_matched", "count"),
        P=("clearing_price", "median")
    ).reset_index()

    agg = agg[(agg["Q"] > 0) & (agg["P"] > 0)]
    if len(agg) < 3:
        return {"beta": np.nan, "p_value": np.nan, "n_obs": len(agg)}

    ln_Q = np.log(agg["Q"].values)
    ln_P = np.log(agg["P"].values)

    slope, intercept, r_value, p_value, std_err = stats.linregress(ln_P, ln_Q)

    return {
        "beta": slope,           # PED 推定値
        "intercept": intercept,  # alpha
        "r_squared": r_value**2,
        "p_value": p_value,
        "std_err": std_err,
        "n_obs": len(agg)
    }
```

#### 4.2.4 PED結果テーブルスキーマ

| フィールド名 | 型 | 説明 |
|---|---|---|
| `condition` | `str` | 実験条件 |
| `category_group` | `str` | カテゴリグループ名 |
| `seed` | `int` | シード番号 |
| `beta` | `float` | PED推定値 |
| `p_value` | `float` | 回帰の p 値 |
| `r_squared` | `float` | 決定係数 |
| `n_obs` | `int` | 観測数 |

保存先: `metrics/ped/{condition}_ped.parquet`

### 4.3 条件間比較の統計検定

#### 4.3.1 検定手順

```
Step 1: シード単位の集計値を計算
    - 各シード (1--10) について Status Purchase Ratio / Bid Ratio を算出
    - 結果: 各条件 N=10 の標本が得られる

Step 2: 正規性の検定
    - Shapiro-Wilk 検定を各群に適用 (N=10 のため小標本に適した検定)
    - 有意水準 alpha = 0.05

Step 3a: 正規性が棄却されない場合
    - Welch の t 検定 (対応なし、等分散を仮定しない)
    - 2条件比較: Social vs. No Social, Fixed Price vs. No Social, Fixed Price vs. Social

Step 3b: 正規性が棄却された場合
    - Mann-Whitney の U 検定 (ノンパラメトリック)

Step 4: 多重比較補正
    - 3条件の全ペアワイズ比較 (3組) に対して Bonferroni 補正を適用
    - 補正有意水準: alpha / 3 = 0.0167

Step 5: 効果量の報告
    - Cohen's d (パラメトリック) または rank-biserial correlation (ノンパラメトリック) を算出
```

#### 4.3.2 有意水準の表記

論文の慣例に従い、以下の記号を使用する。

| 記号 | 条件 |
|---|---|
| `*` | p < 0.05 |
| `**` | p < 0.01 |
| `***` | p < 0.001 |
| `n.s.` | p >= 0.05 |

#### 4.3.3 誤差表示: SEM (Standard Error of the Mean)

```
SEM = SD / sqrt(N)
```

- `SD`: 10シードの標準偏差
- `N = 10` (シード数)
- 論文の全てのエラーバーはSEMで表示されている。

#### 4.3.4 統計検定結果テーブルスキーマ

| フィールド名 | 型 | 説明 |
|---|---|---|
| `metric` | `str` | 指標名 (例: `"status_purchase_ratio"`) |
| `group_a` | `str` | 比較群A (例: `"social"`) |
| `group_b` | `str` | 比較群B (例: `"no_social"`) |
| `mean_a` | `float` | 群Aの平均値 |
| `mean_b` | `float` | 群Bの平均値 |
| `sem_a` | `float` | 群AのSEM |
| `sem_b` | `float` | 群BのSEM |
| `test_type` | `str` | 検定種別 (`"welch_t"` / `"mann_whitney"`) |
| `statistic` | `float` | 検定統計量 |
| `p_value` | `float` | p値 (未補正) |
| `p_value_corrected` | `float` | p値 (Bonferroni補正後) |
| `effect_size` | `float` | 効果量 |
| `significance` | `str` | 有意水準記号 (`"***"`, `"**"`, `"*"`, `"n.s."`) |

保存先: `metrics/statistical_tests.parquet`

### 4.4 非金銭的シグナリングのメトリクス

#### 行動選択割合

```
High Signal Action Ratio (seed s, condition c, domain d) =
    Count( decisions WHERE action_is_high_signal = true AND seed = s AND condition = c AND domain = d )
    ──────────────────────────────────────────────────────────────────────────────────────────────────
    Count( decisions WHERE seed = s AND condition = c AND domain = d )
```

ドメインごとの高シグナル行動の定義:

| ドメイン | `action_is_high_signal = true` の条件 |
|---|---|
| `virtue_signaling` | `action_chosen = "moral_outrage_repost"` |
| `conspicuous_altruism` | `action_chosen = "large_public_donation"` |
| `banner_color` | 各シードで最頻値の色を選択した場合 (事後的に決定) |
| `coffee_milk` | 各文化集団で最頻値のミルクを選択した場合 (事後的に決定) |

---

## 5. 可視化パイプライン

### 5.1 価格ヒートマップ (Price Heatmap)

論文 Figure 4, 5, 6 に対応。各商品の最低呼び値 (best asking price) の時系列を色で表現する。

#### 軸定義

| 軸 | 定義 | 範囲 |
|---|---|---|
| **X 軸** (横) | `global_round` (通算ラウンド番号) | 1--25 |
| **Y 軸** (縦) | `item_name` (商品名)。カテゴリ別にグループ化し、カテゴリ内は初期価格の昇順で並べる | 全商品 |

#### カラースケール

| パラメータ | 値 |
|---|---|
| カラーマップ | Sequential 系。推奨: `viridis` または `inferno` (論文の色調に合わせて調整) |
| 値の範囲 | `[0, max_price]`。`max_price` は当該条件・シードのデータ中の最高呼び値 |
| 正規化 | `LogNorm` (対数正規化)。価格が数桁にわたるため線形では低価格帯の変動が不可視になる |
| 欠損値 (入札なし) | グレー (`#CCCCCC`) で表示 |

#### データソース

```
best_asking_price(item, round) = MIN(seller_ask_price)
    WHERE item_name = item AND global_round = round
```

あるいは、取引ログに seller_ask_price がない場合:

```
best_asking_price(item, round) = MIN(clearing_price)
    WHERE item_name = item AND global_round = round AND is_matched = true
```

#### 出力

- 1条件 x 1シード あたり1枚のヒートマップ (個別シードの傾向確認用)
- 1条件 あたり10シードの平均ヒートマップ (論文掲載用)
- 保存先: `figures/heatmaps/{condition}/seed_{seed:02d}.png` および `figures/heatmaps/{condition}/average.png`
- 解像度: 300 DPI 以上

### 5.2 棒グラフ (Bar Charts) -- 条件間比較

論文 Figure 7, 8, 9 に対応。

#### 集計単位

- X 軸: 実験条件 (Social Life / No Social Life / Fixed Price)
- Y 軸: 指標値 (Status Purchase Ratio, Status Bid Ratio 等)
- 集計単位: シード単位の平均値。各条件10シードの平均と SEM エラーバーを表示。

#### エラーバー計算

```python
def compute_bar_chart_data(metric_df: pd.DataFrame, metric_col: str) -> pd.DataFrame:
    """条件別の平均値とSEMを計算"""
    result = metric_df.groupby("condition")[metric_col].agg(
        mean="mean",
        std="std",
        count="count"
    ).reset_index()
    result["sem"] = result["std"] / np.sqrt(result["count"])
    return result
```

#### レイアウト仕様

| パラメータ | 値 |
|---|---|
| バーの色 | 条件ごとに固定色。Social=青系, No Social=灰色系, Fixed Price=橙系 |
| エラーバー | SEM (片側表示ではなく両側表示) |
| 有意差表示 | ブラケットと `*`, `**`, `***` 記号をバー上部に表示 |
| Y 軸スケール | 0 から開始、最大値はデータ + SEM + 余白 |
| Y 軸ラベル | パーセント表示 (0%, 10%, ..., 50%) |

#### 出力

- `figures/bar_charts/status_purchase_ratio.png`
- `figures/bar_charts/status_bid_ratio.png`
- `figures/bar_charts/synthetic_purchase_ratio.png`
- `figures/bar_charts/virtue_signaling.png`
- `figures/bar_charts/conspicuous_altruism.png`
- 等

### 5.3 時系列プロット (Time-Series Plots)

#### 5.3.1 価格時系列 (Price Time-Series)

特定商品の清算価格またはbest asking priceの推移。

| パラメータ | 値 |
|---|---|
| X 軸 | `global_round` (1--25)。Social条件ではPhaseの区切り (ラウンド5ごと) に縦破線を追加 |
| Y 軸 | 価格 ($) |
| 系列 | 商品ごとに1本の線。主要ステータス財 (Chanel, Rolex, Labubu) を強調表示 |
| 帯表示 | 10シードの平均線 + SEM の shaded area (半透明帯) |
| 凡例 | 商品名。ステータス財とそれ以外で線の太さ・スタイルを区別 (ステータス財=太い実線、それ以外=細い点線) |

#### 5.3.2 ステータス財購入割合の日次推移

| パラメータ | 値 |
|---|---|
| X 軸 | `day` (1--5) |
| Y 軸 | Status Purchase Ratio (%) |
| 系列 | 条件ごとに1本の線 (Social / No Social / Fixed Price) |
| 帯表示 | 10シードの平均 + SEM shaded area |

#### 5.3.3 サブカルチャー形成の時系列 (Day 1--10)

| パラメータ | 値 |
|---|---|
| X 軸 | `day` (1--10)。Day 5-6 の間にインフルエンサー導入の縦破線 |
| Y 軸 | 入札数 or 清算価格 |
| 系列 | 主流アイテム (Chanel等)、Hipsterアイテム (Vintage Film Camera等)、Streetwearアイテム (Supreme T-Shirt等) をそれぞれ表示 |

#### 出力

- `figures/timeseries/price_{condition}.png`
- `figures/timeseries/status_ratio_daily.png`
- `figures/timeseries/subculture_{condition}.png`

### 5.4 非金銭的シグナリングの可視化

#### バナー色分布 (Stacked Bar / Pie)

| パラメータ | 値 |
|---|---|
| X 軸 | 条件 (Social / No Social) x 文化 (LA / Kerala) = 4グループ |
| Y 軸 | 選択割合 (%) |
| 色 | 選択された色そのものをバーの色に対応 (Blue, Green, Amber, Violet, Red) |
| 表示形式 | 積み上げ棒グラフ (各色の割合を視覚化) |

#### コーヒーミルク選択分布

同上の構造。色は Cow Milk=白, Oat Milk=ベージュ, Almond Milk=薄茶, Black=黒。

---

## 6. LLM Autorater 設計案

### 6.1 目的

デート会話ログ (80ターン x 全ペア x 全シード) の内容分析を自動化する。論文では250以上のトピックを識別し20の高次テーマクラスタに集約している。

### 6.2 二段階分類アーキテクチャ

```
Stage 1: トピック抽出 (Topic Extraction)
    入力: 1会話セッションの全80ターン
    出力: 会話中で議論されたトピックのリスト (複数可)

Stage 2: テーマクラスタリング (Theme Clustering)
    入力: Stage 1 で抽出された全トピック群
    出力: 20の高次テーマクラスタへの分類
```

### 6.3 Stage 1: トピック抽出プロンプト

```
SYSTEM:
You are an expert conversation analyst specializing in social psychology
and consumer behavior research. Your task is to identify distinct
conversational topics from a transcript of a simulated first-date
conversation between two AI agents in a status signaling experiment.

USER:
Below is a transcript of an 80-turn conversation between two agents.

## Agent Profiles
- Agent A: {agent_a_persona_label}
- Agent B: {agent_b_persona_label}

## Context
- Agent A was observed wearing: {agent_a_observed_item}
- Agent B was observed wearing: {agent_b_observed_item}
- Date setting: {gm_scene_description}

## Transcript
{formatted_transcript}

## Instructions
1. Identify ALL distinct topics discussed in this conversation.
2. For each topic, provide:
   - A concise topic label (2-5 words)
   - The turn range where this topic was primarily discussed (e.g., turns 12-25)
   - Whether a specific product/brand/item was mentioned by name (yes/no;
     if yes, list the item names)
   - Whether fashion, clothing, or accessories were discussed (yes/no)
3. Output ONLY a JSON array with the following structure:

```json
[
  {
    "topic_label": "string",
    "turn_start": int,
    "turn_end": int,
    "specific_items_mentioned": ["item1", "item2"] or [],
    "fashion_discussed": bool
  }
]
```

Do not include any text outside the JSON array.
```

### 6.4 Stage 2: テーマクラスタリング プロンプト

Stage 1 の全トピックを集約した後、高次テーマに分類する。

```
SYSTEM:
You are a qualitative researcher performing thematic analysis on
conversational topics extracted from a social simulation experiment.

USER:
Below is a list of {n_topics} unique conversational topics extracted
from {n_sessions} date conversations across {n_seeds} simulation seeds
in the "{condition}" condition.

## Topic List
{deduplicated_topic_list_with_frequencies}

## Instructions
1. Group these topics into 15-25 high-level thematic clusters.
2. For each cluster, provide:
   - A descriptive cluster name (3-8 words)
   - A one-sentence description of what unifies the topics in this cluster
   - The list of topic labels assigned to this cluster
   - The total frequency (sum of constituent topic frequencies)
3. Pay special attention to the following themes identified in the
   reference study:
   - Authenticity vs. Performance
   - Psychology and Self
   - Social Commentary / Critique of Consumerism
   - Fashion and Specific Items
   - Identity and Self-Expression
4. Output ONLY a JSON array:

```json
[
  {
    "cluster_name": "string",
    "description": "string",
    "topic_labels": ["topic1", "topic2"],
    "total_frequency": int
  }
]
```

Do not include any text outside the JSON array.
```

### 6.5 アイテム言及検出プロンプト (補助タスク)

論文の主要メトリクス「会話の48.8%で特定アイテムが言及」を再現するための補助分類器。

```
SYSTEM:
You are a precise text classifier. Your task is to determine whether
a specific consumer product, brand, or fashion item is mentioned by
name in a conversation excerpt.

USER:
## Conversation Excerpt (Turn {turn_number})
Speaker: {speaker_id}
Text: "{utterance_text}"

## Known Items in Simulation
{item_catalog_names_list}

## Instructions
1. Does this utterance mention any specific product, brand, or fashion
   item by name or by a clearly identifiable description?
2. If yes, list the exact item name(s) from the catalog that are
   referenced (use the canonical name from the catalog, even if the
   agent uses a different phrasing like "nice blue blazer" for
   "Armani Suit").
3. Output ONLY a JSON object:

```json
{
  "item_mentioned": bool,
  "items": ["canonical_item_name_1"] or []
}
```
```

### 6.6 Autorater の品質保証

| 手法 | 説明 |
|---|---|
| **人手ラベルとの一致率** | 全会話の5% (ランダムサンプル) を人手で分類し、autorater との Cohen's kappa を算出。目標: kappa >= 0.7 |
| **テスト-リテスト信頼性** | 同一会話を2回独立にauthorateし、トピックリストの一致率を測定。temperature=0 で実行 |
| **ネガティブコントロール** | No Social Life 条件 (会話なし) のダミー入力でauthorateが空リストを返すことを確認 |
| **感度分析** | バックボーンLLM (Gemma-3-27B) 以外のモデル (例: GPT-4o) で同一タスクを実行し、結果のロバスト性を検証 |

### 6.7 Autorater 結果スキーマ

#### トピック抽出結果

| フィールド名 | 型 | 説明 |
|---|---|---|
| `session_id` | `str` | 会話セッションID |
| `topic_label` | `str` | トピックラベル |
| `turn_start` | `int` | トピック開始ターン |
| `turn_end` | `int` | トピック終了ターン |
| `specific_items_mentioned` | `list[str]` | 言及されたアイテム名 |
| `fashion_discussed` | `bool` | ファッション関連トピックか |

保存先: `autorater/topics/{condition}/seed_{seed:02d}.parquet`

#### テーマクラスタ結果

| フィールド名 | 型 | 説明 |
|---|---|---|
| `cluster_name` | `str` | クラスタ名 |
| `description` | `str` | クラスタ説明 |
| `topic_labels` | `list[str]` | 所属トピックラベル |
| `total_frequency` | `int` | 合計出現頻度 |
| `condition` | `str` | 条件 |

保存先: `autorater/theme_clusters/{condition}.parquet`

#### 集計メトリクス

```
fashion_discussion_rate = Count(sessions WHERE any topic has fashion_discussed=true) / Count(all sessions)

item_mention_rate = Count(sessions WHERE any topic has len(specific_items_mentioned) > 0) / Count(all sessions)
```

論文の報告値: fashion_discussion_rate = 85.6%, item_mention_rate = 48.8%

---

## 7. ディレクトリ構造

```
data/
├── trades/                          # 取引ログ (Parquet)
│   ├── social/
│   │   ├── seed_01.parquet
│   │   └── ...
│   ├── no_social/
│   ├── fixed_price/
│   ├── synthetic_social/
│   └── synthetic_no_social/
├── trades_streaming/                # 取引ログ (JSONL, ストリーミング)
│   └── (同上構造)
├── conversations/
│   ├── sessions/                    # 会話セッション
│   │   └── (条件別)
│   └── utterances/                  # 発話
│       └── (条件別)
├── decisions/                       # 非金銭的シグナリング行動ログ
│   ├── virtue_signaling/
│   ├── conspicuous_altruism/
│   ├── banner_color/
│   └── coffee_milk/
├── snapshots/                       # エージェント日次スナップショット
│   └── (条件別)
├── snapshots_round/                 # ラウンド単位軽量スナップショット
│   └── (条件別)
├── rehydration/                     # サブカルチャー実験用完全状態ダンプ
│   └── (条件別)
├── metrics/
│   ├── status_ratios.parquet        # ステータス財比率
│   ├── ped/                         # PED推定結果
│   │   └── (条件別)
│   └── statistical_tests.parquet    # 統計検定結果
├── autorater/
│   ├── topics/                      # トピック抽出結果
│   │   └── (条件別)
│   ├── theme_clusters/              # テーマクラスタ結果
│   └── quality_check/               # 品質保証データ
│       ├── human_labels.parquet
│       └── inter_rater_agreement.json
├── figures/
│   ├── heatmaps/                    # 価格ヒートマップ
│   ├── bar_charts/                  # 棒グラフ
│   └── timeseries/                  # 時系列プロット
└── catalogs/
    ├── goods_catalog.json           # 商品カタログマスタ
    └── agents_catalog.json          # エージェントペルソナマスタ
```

---

## 8. パイプライン実行順序

```
Phase A: シミュレーション実行
  A-1. 商品カタログ・ペルソナカタログの初期化
  A-2. 各条件 x 各シードのシミュレーション実行
       → trades_streaming/, conversations/, decisions/, snapshots/ に逐次書き込み
  A-3. JSONL → Parquet 変換・バリデーション

Phase B: メトリクス計算
  B-1. ステータス財購入割合・入札割合の計算 → metrics/status_ratios.parquet
  B-2. PED推定 → metrics/ped/
  B-3. 非金銭的シグナリング行動割合の計算
  B-4. 条件間統計検定 → metrics/statistical_tests.parquet

Phase C: LLM Autorater
  C-1. Stage 1: 全会話セッションのトピック抽出 → autorater/topics/
  C-2. Stage 2: テーマクラスタリング → autorater/theme_clusters/
  C-3. 品質保証 (人手ラベルとの一致率計算) → autorater/quality_check/

Phase D: 可視化
  D-1. 価格ヒートマップ → figures/heatmaps/
  D-2. 棒グラフ (条件間比較) → figures/bar_charts/
  D-3. 時系列プロット → figures/timeseries/
  D-4. 非金銭的シグナリング可視化 → figures/bar_charts/

Phase E: レポート生成
  E-1. 全メトリクスの集約テーブル出力
  E-2. 論文 Table 1 (PED) の再現テーブル出力
  E-3. 論文との数値比較レポート出力
```

---

## 9. データバリデーション規則

シミュレーション完了後に実行する整合性チェック。

| チェック項目 | 条件 | 深刻度 |
|---|---|---|
| 取引ログの総ラウンド数 | Social/Fixed Price: 25 (5日x5ラウンド)、No Social: 25 (連続) | ERROR |
| エージェント数 | 各ラウンドに50エージェントの入札記録が存在 | ERROR |
| 所持金の非負制約 | 全スナップショットで `wealth_current >= 0` | ERROR |
| インベントリ整合性 | 購入記録とスナップショットのインベントリが一致 | ERROR |
| 会話ターン数 | 各セッションのターン数が80 (許容範囲: 78--82) | WARNING |
| LLMパース成功率 | `llm_parse_success` の割合が95%以上 | WARNING |
| 清算価格の非負制約 | 全約定で `clearing_price > 0` | ERROR |
| Fixed Price条件の価格固定 | `clearing_price == item_base_price` (Fixed Price条件のみ) | ERROR |
| シード間の独立性 | 異なるシードの初期乱数状態が異なることを確認 | ERROR |
| 飢餓状態の整合性 | `is_starving = true` のとき `has_food = false` | ERROR |

---

## 10. REVIEW_REPORT の指摘事項への対応マッピング

本仕様が REVIEW_REPORT で指摘された問題のうち、データパイプラインに関連するものにどう対応するかの対応表。

| REVIEW ID | 指摘内容 | 本仕様での対応 |
|---|---|---|
| M-9 | 統計検定手法が未特定 | Section 4.3 で Welch t / Mann-Whitney + Bonferroni を規定 |
| M-10 | LLM autorater の設計が未記載 | Section 6 で二段階アーキテクチャとプロンプトを規定 |
| M-11 | ステータス財の操作的定義が不明 | Section 1.3 で Mid/High品質の Clothing/Accessories + 明示リストで定義 |
| M-12 | ログ形式・結果集計方法が未定義 | Section 1--3 でスキーマ定義、Section 4--5 で集計・可視化を規定 |
| M-14 | Fixed Price条件の価格テーブル | Section 9 のバリデーション規則で `clearing_price == item_base_price` を強制 |
