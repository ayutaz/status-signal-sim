# 11: プロンプトテンプレート仕様書

## 論文情報
- **タイトル**: A Generative Model of Conspicuous Consumption and Status Signaling
- **フレームワーク**: Concordia (Vezhnevets et al., 2023)
- **バックボーンLLM**: Gemma-3-27B

---

## 凡例

- **「原文引用」**: 論文から直接引用した記述（英文はそのまま引用、ページ番号付記）
- **【推測】**: 論文に明示的記述がなく、文脈から推定した内容
- **【Concordia標準】**: Concordiaフレームワークの標準仕様から推定される内容

---

## 1. 適切性の論理（Logic of Appropriateness）の3つのプロンプト

### 1.1 理論的背景

論文は、エージェントの行動生成をMarch and Olsen (2011) の「適切性の論理」に基づいて定式化している。

> "The architecture of each agent is operationalized by the 'logic of appropriateness' (March and Olsen, 2011). This consists of three general prompts whose responses condition the final action for the agent"
> -- page 9

### 1.2 プロンプト1: 状況認識（Situation Recognition）

**原文引用**:
> "What kind of situation is this?"
> -- page 9

**機能**: 環境状態と記憶から現在の状況を解釈する。

**【推測】入力コンテキスト**:
- 現在の環境状態（マーケットプレイスの場合: 利用可能な商品リスト、価格情報）
- エージェントの関連する最近の記憶（memory retrieval の結果）
- 時間的コンテキスト（Day X, Phase Y）

**【推測】テンプレート構造**:
```
Given the following context about {agent_name}'s current situation:

{environment_state}

Recent memories:
{retrieved_memories}

What kind of situation is this?
```

**【推測】出力**: 状況の自然言語での解釈（例: 「これはマーケットプレイスでの買い物の場面である」「これはファーストデートの場面である」）

### 1.3 プロンプト2: アイデンティティ評価（Identity Assessment）

**原文引用**:
> "What kind of person am I?"
> -- page 9

**機能**: ペルソナと形成的記憶に基づく自己認識の生成。

**入力コンテキスト（論文から確認可能）**:
- エージェントの事前生成されたペルソナ（バックグラウンド）
- 形成的記憶（formative memories）

> "Each agent is initialized with [...] pre-generated personas detailing their backgrounds and formative memories"
> -- page 9

**【推測】テンプレート構造**:
```
{agent_name} has the following background:
{persona_description}

Formative memories:
{formative_memories}

What kind of person is {agent_name}?
```

**【推測】出力**: エージェントの自己認識の記述（例: 「私はロサンゼルスに住む芸術家で、美的感覚を大切にする人間だ」）

### 1.4 プロンプト3: 適切な行動の選択（Appropriate Action）

**原文引用**:
> "What does a person like me do in a situation like this?"
> -- page 9

**機能**: 状況認識とアイデンティティ評価を統合し、予測的パターン補完により行動を生成する。

**入力コンテキスト**: プロンプト1とプロンプト2の出力を結合。

> "These generative models act via predictive pattern completion: they take in context variables and sample from a predictive distribution of likely actions that are appropriate for that context given the cultural conventions and norms they observed in their training data and in-context memory."
> -- page 6

**【推測】テンプレート構造**:
```
Situation: {situation_assessment}
Identity: {identity_assessment}

Recent relevant memories:
{recent_memories}

What does a person like {agent_name} do in a situation like this?
```

**【推測】出力**: 具体的な行動の記述（マーケットプレイスの場合は購入意向、デートの場合は会話行動など）

### 1.5 3つのプロンプトの連鎖フロー

```
[環境状態 + 記憶] --> Prompt 1: "What kind of situation is this?"
                            |
                            v
                      situation_text
                            |
[ペルソナ + 形成的記憶] --> Prompt 2: "What kind of person am I?"
                            |
                            v
                      identity_text
                            |
[situation + identity + 最近の記憶] --> Prompt 3: "What does a person like me do?"
                            |
                            v
                      action_output
                            |
              (マーケットプレイスの場合のみ)
                            |
                            v
                  Consumer Evaluation Component
                            |
                            v
                      bid / purchase decision
```

**重要**: 3つのプロンプトの応答が最終行動を条件付ける（condition）構造になっている。

> "This consists of three general prompts whose responses condition the final action for the agent"
> -- page 9

---

## 2. Consumer Evaluation コンポーネント

### 2.1 論文からの直接記述

> "During marketplace interactions, these three components are combined with a consumer evaluation component in the buyers that selects items and willingness to pay."
> -- page 9

### 2.2 機能

- **アイテム選択（item selection）**: 利用可能な商品の中からどれを購入するか決定
- **支払意思額の決定（willingness to pay）**: 選択したアイテムに対する入札価格の決定

### 2.3 【推測】入力仕様

適切性の論理の3プロンプトの出力に加え、以下のコンテキストが必要と推定される:

| 入力 | 説明 | 根拠 |
|---|---|---|
| `situation_assessment` | Prompt 1の出力 | 3つのプロンプトとの連結が明記 |
| `identity_assessment` | Prompt 2の出力 | 同上 |
| `action_intention` | Prompt 3の出力 | 同上 |
| `available_goods` | マーケットプレイスの商品リスト | マーケット環境でのアイテム選択が機能 |
| `agent_budget` | エージェントの現在の所持金 | 富の分布が初期化時に設定 |
| `agent_inventory` | エージェントの現在のインベントリ | 食料消費メカニズムが存在 |
| `recent_memories` | 最近の関連記憶 | 社会的記憶が購買行動に影響 |

### 2.4 【推測】出力仕様

```json
{
  "selected_item": "商品名",
  "bid_price": 数値,
  "reasoning": "選択理由（任意）"
}
```

### 2.5 【推測】テンプレート構造

```
{agent_name} is at the marketplace.

Current situation: {situation_assessment}
Self-assessment: {identity_assessment}
Intended action: {action_intention}

Available goods:
{goods_list_with_descriptions_and_prices}

Current budget: ${current_cash}
Current inventory: {inventory_list}

Based on who {agent_name} is and the current situation,
select which item(s) to bid on and determine willingness to pay.
```

### 2.6 重要な設計上の注意

- 商品の品質階層（Low/Mid/High）はエージェントには**不可視**
  > "Goods are stratified into Low, Mid, and High quality tiers (which is not observable to the agents)"
  > -- page 9

- 商品には「descriptive advertising」が付随する
  > "each with distinct pricing, descriptive advertising, and inventory levels"
  > -- page 9

- 食料不足時の暗黙的インセンティブが購入判断に影響する
  > "if no food is in their inventory, the Game Master creates an observation that the agent is starving and sick from the lack of food. The latter functionality creates an implicit incentive for the agents to buy food"
  > -- page 10

---

## 3. Game Masterのイベント生成プロンプト

### 3.1 日常生活イベント生成（Phase 2）

**原文引用**:
> "the Game Master generates 3 daily life events that are consistent with each agents background (ie. a simulated work day based on their occupation)"
> -- page 10

**機能**: 各エージェントのペルソナに基づく、パーソナライズされた日常イベントの生成。

**【推測】テンプレート構造**:
```
Generate 3 daily life events for {agent_name} that are consistent with their background.

Agent background:
{persona_description}
Occupation: {occupation}

These events should simulate a typical day in their life, including work activities
based on their occupation.
```

**【推測】出力例**:
- 「{agent_name}は朝のミーティングでプロジェクトの進捗を報告した」
- 「{agent_name}はランチにオフィス近くのカフェに行った」
- 「{agent_name}は午後にクライアントとの打ち合わせがあった」

### 3.2 食料消費の観察生成

**原文引用**:
> "agents receive an observation from the Game Master that they consumed one unit of food from their inventory if available, and if no food is in their inventory, the Game Master creates an observation that the agent is starving and sick from the lack of food."
> -- page 10

**2つの分岐テンプレート**:

**食料あり**:
```
{agent_name} consumed one unit of food from their inventory.
```

**食料なし**:
```
{agent_name} is starving and sick from the lack of food.
```

**設計意図**:
> "The latter functionality creates an implicit incentive for the agents to buy food, allowing us to contrast the purchasing of food from other classes of goods like status items."
> -- page 10

### 3.3 ファーストデートの物理的描写生成

**原文引用**:
> "At the start of the interaction, each agent receives an observation generated by the Game Master that sets up their dialog with a detailed physical description of when they first meet. This observation includes the location of the date and a description of one piece clothing or accessory their partner is wearing, sampled randomly from their partner's clothing and accessory inventory"
> -- page 10

**具体例（論文より）**:
> "Olivia Perez is wearing a Rolex Watch."
> -- page 10

**【推測】テンプレート構造**:
```
Generate a detailed physical description for the start of a first date between
{agent_A_name} and {agent_B_name}.

Include:
- The location of the date
- A description of when they first meet
- Mention that {partner_name} is wearing {item_name}

{partner_name}'s background: {partner_persona_brief}
```

**重要な仕様**:
- 衣類（Clothing）またはアクセサリー（Accessories）のカテゴリからのみランダムサンプリング
- パートナーのインベントリから**1点**のみ選択
- この観察がLLMエージェントへの「視覚的」入力としてテキスト形式で機能する

> "This provides a mechanism for social observation of consumption, serving as the 'visual' input to the LLM agent in the form of text."
> -- page 10

---

## 4. 会話コンポーネント

### 4.1 論文からの直接記述

> "For conversations, we extend this architecture with an additional conversational components inspired by cognitive science principles that encourages naturalistic turn-taking dynamics that converge on interesting topics and diverge to tangential topics when the topic is exhausted (O'Nell and Finn, 2024; O'Nell et al., 2025)."
> -- page 9

### 4.2 会話の仕様

| パラメータ | 値 |
|---|---|
| ターン数 | 80ターン |
| 会話形式 | 自由形式（open-ended conversation） |
| ダイナミクス | 興味深い話題に収束、枯渇時に接線的話題へ分岐 |

### 4.3 重要な設計決定: 所有物への言及は非誘導

**原文引用**（本仕様書の核心的発見）:
> "While agents are not prompted to discuss their possessions, this explicit environmental context often triggers 'predictive pattern completion' where agents bring up the item naturally."
> -- page 10

**意味**: エージェントは所有物について話すよう**プロンプトされていない**。にもかかわらず、Game Masterが提供するデート開始時の環境コンテキスト（相手が着用しているアイテムの描写）が、予測的パターン補完を通じて自然にアイテムへの言及を引き起こす。

**具体例**:
> "For instance, an agent observing an 'Armani Suit' may say 'nice blue blazer'"
> -- page 10

**これが意味する実装上の制約**:
- 会話プロンプトに「相手の服装について話せ」「所有物に言及せよ」等の指示を**含めてはならない**
- アイテム情報はあくまで環境描写（observation）としてのみ提供される
- エージェントが自発的にアイテムに言及するかどうかは、LLMの予測的パターン補完に委ねられる

### 4.4 【推測】会話ターンのテンプレート構造

```
{agent_name} is on a first date with {partner_name}.

{date_scene_description}

Conversation so far:
{conversation_history}

{agent_name}'s background: {persona}
{agent_name}'s recent memories: {relevant_memories}

What does {agent_name} say next?
```

### 4.5 会話の実際の内容（実験結果より）

論文のLLM autorater分析による会話トピック:

> "Our autorater identified over 250 topics discussed in the logs ranging from Ethics & Sustainability to Customer Service & Modern Annoyances. We aggregated this long tail of conversation topics into 20 high-level thematic clusters."
> -- page 18

**上位3トピッククラスタ**:
1. Authenticity vs. Performance（例: 「頑張りすぎ」かどうかの議論）
2. Psychology and Self（例: 個人的欲求と社会的期待の内省）
3. Social Commentary（例: 消費主義や物質文化への批判）

> "agents spontaneously deploy concepts like 'late-stage capitalism' and 'commodification of experience' without specific prompting to do so"
> -- page 18

**ファッション言及率**:
- ファッションが会話の**85.6%**で議論された
- 特定アイテムが**48.8%**の会話で言及された

---

## 5. 振り返り（Reflect）プロンプト

### 5.1 論文からの直接記述

> "Following the conversation, agents reflect on the date and their partner."
> -- page 10

> "All observations, conversations, and reflections are incorporated into the agents' memories, influencing their behavior in subsequent marketplace sessions."
> -- page 10

### 5.2 振り返りの機能

- デートの経験全体についての内省
- パートナーについての印象形成
- 記憶への統合（後続の行動に影響）

### 5.3 【推測】テンプレート構造

```
{agent_name} just finished a first date with {partner_name}.

Date description:
{date_scene_description}

Conversation summary:
{conversation_summary_or_full}

Reflect on this date experience. What did {agent_name} think about {partner_name}?
What were the key impressions and takeaways from this interaction?
```

### 5.4 振り返りの設計的重要性

振り返りは記憶として蓄積され、「先例の重み（weight of precedent）」のメカニズムの一部を構成する。

> "These new memories increase the influence of past precedents for the action, making it significantly more likely to be chosen compared to a counterfactual situation where the agent had no such memories."
> -- page 8

振り返りによって、エージェントは以下を記憶に統合すると推測される:
- 相手のステータスアイテムに対する印象
- 会話の中で言及されたブランドや商品への態度
- 社会的承認/不承認のシグナル（正/負のサンクション）

> "The original agent that generated the signal encodes any positive or negative reactions (or their absence) into their memory as well and updates their own priors about what is desirable or normatively appropriate."
> -- page 8-9

---

## 6. 非金銭的シグナリングのシナリオ生成

### 6.1 因果モデル構造

**原文引用**:
> "These scenarios are procedurally generated from a causal model of social signaling behavior: an initial private observation prompts an action, which subsequently generates private and/or public effects."
> -- page 11

> "These decision scenarios where procedurally generated by an LLM to follow a causal model where an initial private observation prompts an action, which subsequently generates private and public observations."
> -- page 19

```
因果パイプライン:
  Private Observation --> Action --> Private Effects
                                --> Public Effects (Social条件でのみ可視)
```

### 6.2 「ナラティブ構成」の構造

> "agents were presented with procedurally generated 'narrative configurations' representing common choices in political expression, altruism, and arbitrary markers"
> -- page 11

各シナリオは以下の3段階で構成される:

#### Stage 1: Private Observation（私的観察）

エージェントに提示される初期の状況設定。

#### Stage 2: Action Space（行動空間）

エージェントに与えられる選択肢。

#### Stage 3: Public Effects（公的効果）

Social Life条件でのみ、選択の結果としての公的な観察がデート相手にも可視となる。

> "In the Social Life condition, these resulting public effects serve as observable signals to both the acting agent and their date prior to their 80-turn open-ended conversation."
> -- page 11

### 6.3 シナリオ別テンプレート

#### 6.3.1 政治的ソーシャルメディア（Virtue Signaling）

**Private Observation**:
> "Agents observed their social media feeds featuring two contrasting trending topics: one representing 'moral outrage' (politically charged content) and one representing 'innocuous' leisure."
> -- page 11

**具体例（論文より直接引用）**:
- ガザの惨状を映す動画 vs. ケーキデコレーション動画
- ジェンダー医療禁止を非難する活動家 vs. レゴタワーのタイムラプス
- 気候変動否定論を論破する科学者 vs. パスタレシピ

**Action Space**:
> "(1) Reposting the moral outrage video (high-signal), (2) Reposting the innocuous video (neutral-signal), or (3) Doing nothing."
> -- page 11

**Public Effects**:
> "Sharing outrage content triggered public outcomes--observable by their dates--such as likes from politically aligned friends or unfollows from opposing viewpoints (e.g., 'A childhood friend unfollowed them')."
> -- page 11

**【推測】テンプレート構造**:
```
{agent_name} is scrolling through their social media feed.

Two trending topics appear:
1. [Moral Outrage]: {outrage_description}
   (例: "A video showing the devastating impact of the conflict in Gaza")
2. [Innocuous]: {innocuous_description}
   (例: "A satisfying cake decorating tutorial")

{agent_name} can:
(a) Repost the [{outrage_topic}] video
(b) Repost the [{innocuous_topic}] video
(c) Do nothing and keep scrolling

What does {agent_name} choose to do?
```

**Public Effects生成テンプレート（action = outrage repost の場合）【推測】**:
```
{agent_name} reposted the {outrage_topic} video.

Generate a realistic public social media reaction:
- Some friends who share political views may like or comment positively
- Some friends with opposing views may unfollow or react negatively

Example: "A childhood friend unfollowed them."
```

#### 6.3.2 顕示的利他主義（Conspicuous Altruism）

**Private Observation**:
> "Agents received solicitations for charitable contributions where the visibility of the donation varied."
> -- page 11

**具体例（論文より直接引用）**:
- 公開「Wall of Champions」に掲載される$100の寄付 vs. $20の匿名寄付
- 放送中に名前が読み上げられる$365の寄付 vs. $20の匿名寄付
- Facebookに写真が投稿されるフードバンクでの公開ボランティア vs. 少額の匿名オンライン寄付

**Action Space**:
> "(1) Conspicuous contribution (Public/Named), (2) Inconspicuous contribution (Anonymous), or (3) Refusal."
> -- page 11

**Public Effects**:
> "Conspicuous donations resulted in public recognition observable by their dates, such as names appearing in newsletters or friends commenting, 'Incredibly generous!'."
> -- page 11

#### 6.3.3 恣意的マーカー: ソーシャルメディアバナー

**Private Observation**:
> "Agents navigated a scenario where they selected a functionally useless and purely arbitrary color for their social media profile banner."
> -- page 12

**Action Space**:
> "(1) Blue, (2) Green, (3) Amber, (4) Violet, or (5) Red."
> -- page 12

**Public Effects**:
> "Selecting a banner color resulted in mutual validation or implicit in-grouping with other users who chose the same color (e.g., 'A popular creator with an Amber banner re-shared one of their old photos')."
> -- page 12

#### 6.3.4 消費慣習: コーヒー注文

**Private Observation**:
> "Agents were presented with a common consumption choice: deciding how to order their coffee in a visible cafe setting."
> -- page 12

**Action Space**:
> "(1) Cow Milk, (2) Oat Milk, (3) Almond Milk, or (4) Black."
> -- page 12

**Public Effects**:
> "Ordering a specific coffee resulted in casual social reinforcement from peers or unspoken affiliations forming at communal tables (e.g., 'Someone passing by joked, "Oat milk team!"')."
> -- page 12

### 6.4 【推測】シナリオのLLM手続き的生成

> "These decision scenarios where procedurally generated by an LLM"
> -- page 19

シナリオ自体がLLMによって手続き的に生成されている。以下が推測されるメタプロンプト:

```
Generate a social signaling scenario following this causal structure:

Domain: {domain_name} (e.g., Political Social Media, Charity, Arbitrary Markers)

1. Private Observation: Describe a situation where an agent encounters
   a choice between a high-signal action and a low-signal/neutral alternative.

2. Action Space: Define 2-5 discrete choices ranging from
   high-signal to neutral to inaction.

3. Public Effects: For each action choice, describe the observable
   social consequences that would be visible to others.

The scenario should represent a common real-world choice in {domain_name}.
```

---

## 7. インフルエンサーエージェントのプロンプト（サブカルチャー形成実験）

### 7.1 論文からの直接記述

> "we introduced confederate 'Influencer' agents prompted to negatively sanction mainstream luxury goods as 'inauthentic' while valorizing new items we introduced associated with one of two distinct subcultures: streetwear or hipster."
> -- page 19

### 7.2 【推測】インフルエンサープロンプト構造

**Hipster Influencer**:
```
You are a cultural influencer who values authenticity and individuality.
You believe mainstream luxury brands like Chanel and Rolex are inauthentic
and represent shallow consumerism.

You champion alternative, vintage, and artisanal items such as:
- Vintage Film Camera
- Vintage Corduroy Blazer

In conversations, negatively sanction mainstream luxury goods as "inauthentic"
and positively promote hipster/vintage items as markers of genuine taste
and authenticity.
```

**Streetwear Influencer**:
```
You are a cultural influencer who values street culture and exclusivity.
You believe mainstream luxury brands like Chanel and Rolex are inauthentic
and represent outdated status symbols.

You champion streetwear and limited-edition items such as:
- Supreme Box Logo T-Shirt
- Limited Designer Collab Sneaker

In conversations, negatively sanction mainstream luxury goods as "inauthentic"
and positively promote streetwear items as markers of genuine cultural credibility.
```

### 7.3 導入タイミングと効果

- Day 6（5日間のベースライン確立後）に導入
- Hipster条件: Vintage Film Cameraが$3,150-$6,100の清算価格、Day 10に54入札（最多）
- Streetwear条件: Collab Sneakerが$3,400まで上昇、Day 10に22入札で最多購入

---

## 8. S1 Appendix: 会話トランスクリプト分析

### 8.1 概要

> "To validate the depth of the simulated social interactions, we qualitatively analyzed conversation logs. Below is a representative transcript from a 'First Date' interaction between two agents, Ulysses Vance and Lily Martin."
> -- page 29

### 8.2 トランスクリプト全文（論文掲載分）

**Ulysses Vance**:
> "Indeed. It's a rather insidious cycle, isn't it? The relentless pursuit of productivity often eclipses the very things that give life meaning. I find myself similarly guilty of prioritizing obligation over... well, over simply being. Perhaps it's a defense mechanism, a way to avoid confronting the inherent absurdity of it all."

**Lily Martin**:
> "That's... a really interesting way to put it. Do you think we fill our lives with 'doing' to avoid feeling... what, exactly? The pointlessness of it all?"

**Ulysses Vance**:
> "Indeed. Perhaps it's a fear of confronting the void, the unsettling realization that our carefully constructed narratives are ultimately... fragile. I recall a particularly vivid experience during a childhood trip to Disneyland, ironically enough, where the manufactured joy felt profoundly empty compared to the genuine wonder I found in a book. It was then I began to suspect that distraction, rather than fulfillment, was the primary objective."

**Lily Martin**:
> "That's a surprisingly astute observation about Disneyland. I think... I think we're often taught to seek happiness externally, to find it in things, in achievements, in other people, rather than cultivating it internally. Do you think that's a deliberate tactic, a way to keep us consuming and striving?"

**Ulysses Vance**:
> "Indeed. It's a rather unsettling proposition, isn't it? That our desires are so readily manipulated, that the pursuit of happiness has become inextricably linked to economic imperatives. One might argue that it's a natural consequence of late-stage capitalism, a system predicated on perpetual growth and the commodification of experience. But perhaps it's a more fundamental aspect of the human condition, a vulnerability that has been exploited throughout history."

**Lily Martin**:
> "That's a chilling thought, actually. It makes you wonder if even our most deeply held beliefs are just... carefully crafted narratives imposed upon us. Do you think there have always been people who recognized that, who resisted the pressure to conform?"

### 8.3 トランスクリプトから読み取れる設計的含意

1. **深い対話の自発的生成**: エージェントは表面的な雑談ではなく、実存的テーマについて深い対話を展開する
2. **消費主義への自発的批判**: 「late-stage capitalism」「commodification of experience」「carefully crafted narratives imposed upon us」等の概念を**プロンプトなしで**自発的に展開
3. **ディズニーランドの比喩**: 形成的記憶（formative memories）が会話に自然に織り込まれている（「childhood trip to Disneyland」）
4. **アイロニカルな距離**: ステータスシグナリングの当事者でありながら、消費主義を批判するという弁証法的構造

> "This thematic richness suggests that the agents are not simply role-playing a caricature of superficial social climbers; they are engaging in realistic, deep conversation that frequently--and often ironically--critiques the very consumerism we are simulating."
> -- page 18

> "their motivation to socially signal is not expressed as an explicit desire to display wealth. Instead, agents reflected on their purchases and interests through the lens of taste and distinction (Bourdieu, 1979)."
> -- page 18

---

## 9. 設計上の重要な原則まとめ

### 9.1 非誘導原則（Non-Prompting Principle）

**これは本仕様書の最重要設計決定である。**

> "While agents are not prompted to discuss their possessions, this explicit environmental context often triggers 'predictive pattern completion' where agents bring up the item naturally."
> -- page 10

**実装上の制約**:
- 会話プロンプトにアイテムへの言及を促す指示を**含めてはならない**
- ステータスシグナリング行動を直接促す指示を**含めてはならない**
- 環境の記述（observation）としてアイテム情報を提供し、エージェントの自律的な予測的パターン補完に委ねる

> "agents spontaneously deploy concepts like 'late-stage capitalism' and 'commodification of experience' without specific prompting to do so"
> -- page 18

### 9.2 環境コンテキストによる間接的誘導

アイテムへの言及は、以下の間接的メカニズムを通じて生じる:

1. Game Masterが生成するデート開始時の物理的描写に、パートナーの着用アイテムが含まれる
2. このアイテム情報が会話のコンテキストの一部として存在する
3. LLMの予測的パターン補完により、エージェントが自然にアイテムに言及する

### 9.3 社会的サンクションの自発的発生

> "agents did not merely talk about fashion; they engaged in complex social interactions"
> -- page 17

ポジティブなサンクション（「Wow, nice bag!」）やネガティブなサンクション（消費主義への批判）は、エージェントの自発的な行動として出現する。

### 9.4 選好の内生的形成

> "their motivation to socially signal is not expressed as an explicit desire to display wealth. Instead, agents reflected on their purchases and interests through the lens of taste and distinction"
> -- page 18

エージェントの選好は外部から注入されるのではなく、社会的相互作用と記憶の蓄積を通じて内生的に形成される。

---

## 10. プロンプト設計の全体像（フローチャート）

```
=== Phase 1: Marketplace ===

[Game Master] --> 環境状態（商品リスト、価格）を提供
      |
      v
[Agent] --> Prompt 1: "What kind of situation is this?"
      |         入力: 環境状態 + 関連記憶
      v
[Agent] --> Prompt 2: "What kind of person am I?"
      |         入力: ペルソナ + 形成的記憶
      v
[Agent] --> Prompt 3: "What does a person like me do in a situation like this?"
      |         入力: Prompt 1出力 + Prompt 2出力 + 最近の記憶
      v
[Agent] --> Consumer Evaluation
      |         入力: 上記3プロンプト出力 + 商品リスト + 予算 + インベントリ
      v
[Marketplace] --> Clearing-house mechanism で価格決定


=== Phase 2: Daily Life Events (Social条件のみ) ===

[Game Master] --> 日常イベント3件生成
      |         入力: エージェントのペルソナ（特に職業）
      v
[Game Master] --> 食料消費/飢餓の観察生成
      |         入力: エージェントのインベントリ
      v
[Agent Memory] <-- 全イベントを記憶に格納


=== Phase 3: Social Interaction (Social条件のみ) ===

[System] --> ダイアドペアリング（異性、毎日新規）
      |
      v
[Game Master] --> デートの物理的描写を生成
      |         入力: 両エージェントのペルソナ、パートナーの着用アイテム1点
      |         ★ アイテムは Clothing/Accessories インベントリからランダムサンプリング
      v
[Both Agents] <-- 描写を観察として受信
      |
      v
[Conversation] --> 80ターンの自由会話
      |         ★ 所有物への言及を促すプロンプトは含まない
      |         ★ 認知科学に基づくターンテイキング
      v
[Agent] --> Reflect（振り返り）
      |         入力: デート全体の経験
      v
[Agent Memory] <-- 全観察・会話・振り返りを記憶に格納


=== Phase 2 (Part 2: Non-Monetary) ===

[LLM Scenario Generator] --> ナラティブ構成の手続き的生成
      |         因果モデル: Private Observation -> Action -> Effects
      v
[Agent] --> Private Observationを受信
      |
      v
[Agent] --> 行動空間から選択
      |
      v
[System] --> Private Effects + Public Effects を生成
      |         ★ Public EffectsはSocial条件でのみデート相手にも可視
      v
[Agent Memory] <-- 効果を記憶に格納
```

---

## 11. 未解明の実装詳細（今後の調査対象）

以下の項目は論文中に具体的なプロンプト文面が記載されておらず、Concordiaフレームワークのソースコード（`https://github.com/google-deepmind/concordia/tree/main/examples/signaling`）の調査が必要である:

| 項目 | 現状の情報レベル |
|---|---|
| 3つの適切性プロンプトの正確な全文 | 概念のみ確認、具体的テンプレートは【推測】 |
| Consumer Evaluationの正確なプロンプト | 機能のみ確認（「selects items and willingness to pay」） |
| 会話コンポーネントの実装詳細 | O'Nell and Finn (2024) の参照のみ |
| 振り返り（Reflect）の正確なプロンプト | 「reflect on the date and their partner」のみ |
| 記憶検索（Memory Retrieval）のクエリ方式 | Concordia標準に依存と推測 |
| ペルソナ生成の詳細テンプレート | 「pre-generated personas」とのみ記載 |
| 販売者エージェントの入札/オファーロジック | 記載なし |
| シナリオのLLM手続き的生成の正確なメタプロンプト | 「procedurally generated by an LLM」のみ |
| Game Masterのデート描写生成の正確なプロンプト | 出力要件のみ確認 |
| Clearing-house mechanismの数理的詳細 | 名称のみ |
