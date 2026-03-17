# 13. Memory Architecture and Agent Cognitive System

論文 "A Generative Model of Conspicuous Consumption and Status Signaling" (Cross et al., 2026) から抽出した、エージェントの記憶システムとアーキテクチャの詳細。

---

## 1. Figure 1 の説明テキスト -- Memory Stream アーキテクチャ概念図

Figure 1 のキャプション原文:

> "The figure illustrates how status preferences shift dynamically through agent-to-agent interaction rather than hard-coded utility functions. (Left) The Initial Preference Distribution shows an agent with a current snapshot of its preferences. (Middle) During the Social Interaction & Signal Transmission phase, the focal agent (left) interacts with a partner displaying a distinct status signal (an Armani blazer). The dialogue, which includes both casual conversation and specific acknowledgment of the item, is encoded into the agent's memory stream (depicted in the architecture schematic below). (Right) The Updated Preference Distribution shifts toward the observed status symbol (Armani Suit)."

図の構成要素:
- **左パネル**: Initial Preference Distribution -- エージェントの現時点での選好スナップショット
- **中央パネル**: Social Interaction & Signal Transmission -- 焦点エージェントがパートナーのステータスシグナル（Armani blazer）を観察し対話する場面。対話内容が **memory stream** にエンコードされる。アーキテクチャの模式図がこのパネル下部に描写される
- **右パネル**: Updated Preference Distribution -- 観察されたステータスシンボル（Armani Suit）方向へ選好分布がシフトした状態

---

## 2. エージェントの認知コンポーネントの接続方法

### 2.1 Concordia フレームワーク基盤

エージェントは Concordia フレームワーク (Vezhnevets et al., 2023) 上に構築される。Concordia は以下を提供する:

- **永続的エージェントアイデンティティ**: 会話・内省・記憶・行動が可能
- **モジュール設計**: コンポーネントを組み合わせて多様な認知形態を実装可能
  - memory retrieval（記憶検索）
  - self-reflection（自己内省）
  - reasoning（推論）
  - action（行動）
- **バックボーン LLM**: Gemma-3-27B が全実験で使用される

### 2.2 Logic of Appropriateness アーキテクチャ

各エージェントのアーキテクチャは "logic of appropriateness" (March and Olsen, 2011) に基づき運用される。以下の3つの一般プロンプトの応答が最終行動を条件付ける:

1. **"What kind of situation is this?"** -- 状況認識コンポーネント
2. **"What kind of person am I?"** -- 自己認識コンポーネント
3. **"What does a person like me do in a situation like this?"** -- 行動生成コンポーネント

### 2.3 追加コンポーネント

- **消費者評価コンポーネント (Consumer Evaluation Component)**: マーケットプレイス場面で buyer エージェントに追加。アイテム選択と支払意思額 (WTP) を決定する
- **会話コンポーネント**: 認知科学原理に基づくターンテイキングダイナミクスを実装。興味深いトピックに収束し、トピック枯渇時に逸脱する自然な対話を促進する (O'Nell and Finn, 2024; O'Nell et al., 2025)

### 2.4 接続フロー

```
[状況認識] --> [自己認識] --> [行動生成] --> 最終行動
       \          |          /
        \         |         /
         v        v        v
     [Memory Stream (全記憶蓄積)]
              |
     [Consumer Evaluation / Conversation Component]
```

---

## 3. 記憶に格納される情報の種類と具体例

### 3.1 記憶の入力ソース

memory stream に格納される情報は以下の種類に分類される:

| 種類 | 説明 | 具体例 |
|------|------|--------|
| **Formative Memories** | エージェント初期化時に設定される背景・形成的記憶 | ペルソナの経歴、バックグラウンド |
| **Environmental Observations** | Game Master が生成するイベント観察 | "Olivia Perez is wearing a Rolex Watch." |
| **Marketplace Experiences** | マーケットプレイスでの購買・入札の私的経験 | 購入した商品、価格、競り結果 |
| **Daily Life Events** | Game Master が各エージェントの背景と整合的に生成する日常イベント（1日3件） | 職業に基づくシミュレートされた勤務日 |
| **Food Consumption Observations** | 食料消費または飢餓状態の観察 | "agent consumed one unit of food" / "agent is starving and sick from the lack of food" |
| **Social Interaction Dialogues** | ファーストデートでの80ターンの自由会話 | 下記「Armani Suit → nice blue blazer」例参照 |
| **Partner Observations** | デート開始時にパートナーの外見・装備品を記述するテキスト | "date partner is wearing a Chanel Handbag" |
| **Post-interaction Reflections** | 会話後のデートおよびパートナーに関する内省 | デートの評価、パートナーへの印象 |

### 3.2 「Armani Suit → nice blue blazer」対話例

この具体例は論文 Section 3.1.4 (Social Life Condition) に記載される:

> "Agents then engage in an open-ended conversation for 80 turns. While agents are not prompted to discuss their possessions, this explicit environmental context often triggers 'predictive pattern completion' where agents bring up the item naturally. For instance, an agent observing an 'Armani Suit' may say 'nice blue blazer' (example of simulation dialogue referenced in Figure 1)."

重要なメカニズム:
- エージェントは所有物について話すよう **明示的に指示されていない**
- 環境コンテキスト（パートナーの装備品観察）が **predictive pattern completion** を自然に誘発する
- "Armani Suit" という高級ブランドの正式名称ではなく "nice blue blazer" という自然な表現で言及する点が、LLM エージェントの自然言語生成能力を示す
- この対話が memory stream にエンコードされ、後続のマーケットプレイス行動に影響を与える

### 3.3 記憶の機能的役割

記憶 $m_s$ は Conjecture 1 において形式的に定義される:

- $p(a_s | c)$: 社会的記憶なしでのステータスシグナリング行動の基準確率
- $p(a_s | c, m_s)$: 社会的記憶ありでの確率
- 予測: $p(a_s | c, m_s) > p(a_s | c)$ -- 社会的露出の記憶が行動確率を増加させる

これを論文では **"weight of precedent"**（先例の重み）と呼ぶ -- 他者の過去の行動に関する記憶の蓄積が、現在の意思決定をバイアスする訓練データとして機能する生成メカニズム。

---

## 4. 二重時間スケール学習モデル

### 4.1 Slow Priors = LLM 事前学習

論文 p.21 の記述:

> "In computational terms, cultural learning operates with slow and fast learning rates. Here, the LLM's pretraining approximates the long timescale of cultural accumulation to imbue the model with foundational priors, while the fast, in-context learning from social memories approximates the belief updating humans undergo when observing new social signals."

| 時間スケール | 対応するメカニズム | 人間における対応物 | 機能 |
|-------------|-------------------|-------------------|------|
| **Slow (長期)** | LLM の事前学習 (pretraining) | 長期的な文化蓄積、教育、養育 | 基盤的な文化的プライオア（厚い記号体系の基盤知識）を付与 |
| **Fast (短期)** | In-context learning（社会的記憶からの文脈内学習） | 新しい社会的シグナルを観察した際の信念更新 | 社会的相互作用を通じた即時的な選好変化 |

### 4.2 二重時間スケールの実験的検証

この二重構造は「Cultural Priors and Path-Dependent Conventions」実験 (Figure 10) で実証される:

- **ロサンゼルス集団** vs **ケーララ集団** に同一の任意選択課題（ソーシャルメディアバナーの色、コーヒーのミルク選択）を提示
- 結果:
  - ロサンゼルス: Oat Milk / Black coffee を好む（西洋都市部のライフスタイルトレンドを反映 = slow priors）
  - ケーララ: Cow Milk を圧倒的に好む（伝統的インドのコーヒー文化 filter kaapi を反映 = slow priors）
  - Social Life 条件でこれらの文化的プライオアがさらに **増幅** される（= fast in-context learning の効果）

### 4.3 実装上の含意

再現実装では以下を分離して実装する必要がある:

1. **Slow layer**: LLM のパラメトリック知識（変更不可）-- ペルソナ背景・文化的知識として機能
2. **Fast layer**: Memory stream への書き込み/読み出し -- in-context window に社会的記憶を挿入することで信念更新を実現

---

## 5. "Thick vs. Thin Semiotic Codes" (Walzer, 2019)

### 5.1 理論的区別

論文 p.7 の記述:

> "As these local equilibria stabilize, they coalesce into 'thick' semiotic codes -- deeply embedded, historically grounded systems of meaning that enforce in-group solidarity, rather than 'thin,' universally applicable principles (Walzer, 2019)."

| 概念 | 定義 | 特性 | 例 |
|------|------|------|-----|
| **Thick semiotic codes** | 深く埋め込まれた、歴史的に基盤を持つ意味体系 | 内集団の連帯を強制する。文脈依存的・局所的・経路依存的 | ケーララの Cow Milk 文化、ロサンゼルスの Oat Milk トレンド、Bourdieu の "taste of luxury" |
| **Thin semiotic codes** | 普遍的に適用可能な原則 | 文脈非依存的・抽象的・普遍的 | （論文内で具体例は少ないが、CST のコスト変数のような単一次元的原理が該当） |

### 5.2 論文における位置づけ

- **厚い記号体系の多次元的意味** (thick multidimensional semiotic nature of status) を捉えることが、本論文のアパラタスの付加価値である (p.22)
- Costly Signaling Theory はシグナルの多次元的意味を単一のコスト変数に圧縮するため、文脈依存的なシグナリング行動の多様性を説明できない
- LLM は自然言語コンテキスト変数に基づく予測分布を条件付けることで、"thick descriptions" を直接処理・生成できるため、この厚い記号体系のモデル化に適している

### 5.3 二重時間スケールとの関係

"Thick" コードの形成は二重時間スケールの **相互作用** の産物:

1. 深く刻まれた "thick" な文化的プライオアが行動の継承された意味を供給（slow timescale）
2. 社会的影響とイミテーションがその伝播を駆動（fast timescale）

> "the social construction of status signals is the product of two interacting dynamics across long and short timescales: the deeply ingrained, 'thick' cultural priors that supply the inherited meaning of a behavior, and the social influence and imitation that drives its contagion."

---

## 6. 付録 p.23: 記憶システム簡素化に関する記述

論文 p.23 (Discussion セクション末尾) に以下の記述がある:

> "There are still limitations that require further development in LLM social simulation (Anthis et al., 2025). LLM responses lack diversity and are biased by their training data, with various differences between models. Furthermore, our current cognitive architecture relies on a memory system that is impoverished compared to the density of human episodic recall; this simplification likely contributes to the accelerated timescale of our results, where equilibrium selection occurs over five simulated days rather than the months or years often required in reality."

### 6.1 記述の要点

- **現在の認知アーキテクチャの記憶システムは、人間のエピソード記憶の密度に比べて「貧弱」(impoverished) である**
- この簡素化が結果の **加速されたタイムスケール** に寄与している可能性が高い
  - シミュレーション: 均衡選択が **5 シミュレーション日** で発生
  - 現実: 通常 **数ヶ月から数年** を要する
- LLM の応答多様性の欠如と訓練データへのバイアスも制限事項として併記される

### 6.2 再現実装への含意

記憶システムの簡素化は以下のトレードオフを意味する:

| 側面 | 現状の実装 | 理想的な実装 |
|------|-----------|-------------|
| 記憶密度 | 低い -- 主要イベントのみ記録 | 高い -- 人間のエピソード記憶に匹敵する密度 |
| 時間スケール | 加速（5日で均衡到達） | 現実的（月〜年単位） |
| 計算コスト | 低い | 高い（context window の制約） |
| 実装優先度 | 現論文の手法をまず忠実に再現 | 将来的に記憶の豊かさを拡張 |

現論文の手法では memory stream の簡素さが意図的設計判断であり、再現実装でもまずはこの簡素な設計を踏襲すべきである。

---

## 7. 再現実装向けまとめ: Memory Stream の実装要件

### 7.1 データ構造

```
MemoryEntry:
  - timestamp: int (simulation day, phase)
  - source: enum {FORMATIVE, OBSERVATION, MARKETPLACE, DAILY_EVENT,
                  FOOD_STATUS, SOCIAL_DIALOGUE, PARTNER_OBSERVATION, REFLECTION}
  - content: str (自然言語テキスト)
  - visibility: enum {PRIVATE, PUBLIC}
```

### 7.2 書き込みタイミング

1. **初期化時**: Formative memories（ペルソナ背景）
2. **Phase 1 (Marketplace)**: 購買・入札結果
3. **Phase 2 (Daily Life)**: Game Master 生成の日常イベント (3件/日) + 食料消費観察
4. **Phase 3 (Social)**: パートナー外見観察 -> 80ターン対話 -> デート後の内省

### 7.3 読み出し方法

- Logic of Appropriateness の3プロンプトに対する応答生成時に、関連記憶を in-context window に挿入
- 記憶検索メカニズムの詳細は Concordia フレームワークの実装に依存

### 7.4 信念更新メカニズム

- **パラメトリック更新なし**: LLM の重みは変更しない（slow priors は固定）
- **コンテキスト更新のみ**: 新しい記憶を memory stream に追加し、次回の行動生成時に in-context で参照される（fast learning）
- 社会的記憶 $m_s$ の蓄積が "weight of precedent" として機能し、ステータスシグナリング行動の確率を増加させる
