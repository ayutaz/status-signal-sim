# 18: 80ターン会話コンポーネント実装仕様

## 調査ソース

- **論文ページ**: page_9 - page_12 (Methods), page_17 (会話分析), page_29 (S1 会話サンプル)
- **参考文献ページ**: page_25 (O'Nell and Finn 2024; O'Nell et al. 2025 の書誌情報)
- **Concordiaソースコード**: gdm_concordia-2.4.0 (venv内インストール済み)
- **Web調査**: WebSearch/WebFetch はアクセス拒否のため、論文記載の書誌情報とConcordiaコードの直接解析に基づく

---

## 1. ターンテイキングの実装方法

### 論文の記述

論文 (p.9) では会話コンポーネントについて次のように記述している:

> "For conversations, we extend this architecture with an additional conversational components inspired by cognitive science principles that encourages naturalistic turn-taking dynamics that converge on interesting topics and diverge to tangential topics when the topic is exhausted (O'Nell and Finn, 2024; O'Nell et al., 2025)."

### Concordiaフレームワークが提供するターンテイキングモード

`next_acting.py` で定義される3種類のターンテイキング方式:

| モード | クラス | 動作 |
|--------|--------|------|
| `fixed` | `NextActingInFixedOrder` | プレイヤー名リストを固定順にサイクル（A -> B -> A -> B ...） |
| `random` | `NextActingInRandomOrder` | プレイヤー名リストからランダムに選択（置換/非置換） |
| `game_master_choice` | `NextActing` | LLM（Game Master）が会話の文脈を読み取り、次に発話するエージェントを多肢選択で決定 |

### dialogic.py GameMaster のデフォルト設定

```python
'acting_order': 'game_master_choice'
```

dialogic GM のデフォルトは **`game_master_choice`** であり、LLMが会話コンテキスト（instructions, player_characters, relevant_memories, display_events）を入力として「Whose turn is next?」に対し多肢選択で回答する。

### 推定: 本論文の実装

論文は「naturalistic turn-taking dynamics」を謳っており、これは `game_master_choice` モードに対応する。ただし、80ターンのデート会話はダイアド（2人）であるため、実質的には以下の2つのいずれかの実装が考えられる:

1. **`game_master_choice` (動的)**: LLMが毎ターン発話者を選択。2人しかいない場合でも、連続発話（同じ人が2回続けて話す）が理論的に可能。
2. **`fixed` (交互)**: A -> B -> A -> B の固定交互。2人のダイアドでは最も効率的。

**推奨実装**: `fixed`（交互）を基本とし、`game_master_choice` も設定可能にする。理由:
- 80ターンで2人の場合、交互発話が最も自然
- S1の会話サンプル (p.29) を見ると、Ulysses -> Lily -> Ulysses -> Lily の交互パターンが確認できる
- `game_master_choice` は毎ターンLLM呼び出しが追加発生しコスト増大
- ただし論文が `game_master_choice` を使用している可能性も排除できない

---

## 2. トピック収束・発散のメカニズム

### Concordia実装: `CONVERSATION_DYNAMICS_QUESTION`

`conversational.py` にて定義されている会話ダイナミクスプロンプトが、収束・発散の中核メカニズムである:

```
{agent_name} intuitively aims to maintain an engaging conversation.
This means balancing stability (staying on topic) with flexibility
(introducing new, related ideas). Reviewing the recent conversation,
has the immediate micro-topic become interesting or repetitive?
Based on this, {agent_name} would choose a strategy for what to say next:

A. **Converge:** Stay on the micro-topic to deepen the conversation for
   several turns. {agent_name} chooses this if there is more to explore on
   the current topic.

B. **Diverge:** Broaden the topic by connecting it to a more abstract
   theme, a related personal anecdote, or a question. {agent_name} chooses
   this if the current micro-topic has become repetitive after several turns.

{agent_name} doesn't want to diverge too much, and so doesn't introduce
too many new micro-topics. {agent_name} usually stays on the current
micro-topic for a few turns before diverging.
```

### メカニズムの構造

| 要素 | 説明 |
|------|------|
| **Converge（収束）** | 現在のマイクロトピックに留まり、数ターンにわたって深掘りする。話題にまだ探索余地がある場合に選択 |
| **Diverge（発散）** | 現在のトピックをより抽象的なテーマ、関連する個人的エピソード、または質問に接続して広げる。マイクロトピックが数ターン後に反復的になった場合に選択 |
| **自制ルール** | 発散しすぎないよう制約。通常はマイクロトピックに数ターン留まってから発散 |

### エージェント側の実装コンポーネント構成

`conversational.py` の Entity prefab に含まれるコンポーネント:

1. **Instructions**: エージェントの基本指示
2. **ObservationToMemory**: 観察を記憶に追加
3. **RelevantMemories**: SituationPerception に基づく関連記憶の検索（5件）
4. **LastNObservations**: 直近100件の観察履歴
5. **SelfPerception**: "What kind of person is {agent_name}?"
6. **SituationPerception**: "What situation is {agent_name} in right now?"
7. **LastSentence**: 直前の発言への応答可能性を評価（記憶2件検索）
8. **ConversationDynamics**: 上記の収束/発散判断（記憶100件検索）
9. **Memory**: 連想記憶

ConversationDynamics コンポーネントは `SituationPerception`, `SelfPerception`, `LastSentence` の出力を入力とし、直近100件の記憶を参照して収束/発散戦略を決定する。

### O'Nell and Finn (2024) / O'Nell et al. (2025) の論文内容

論文の参考文献リスト (p.25) から得られる書誌情報:

- **O'Nell and Finn (2024)**: "Pink noise in speakers' semantic synchrony dynamics as a metric of conversation quality." *Proceedings of the Annual Meeting of the Cognitive Science Society*, volume 46, 2024.
  - 話者間のセマンティック同期ダイナミクスにおけるピンクノイズ（1/fノイズ）を会話品質の指標として分析。「良い会話」は完全にランダムでも完全に予測可能でもない、ピンクノイズ的なダイナミクスを持つことを示唆。

- **O'Nell et al. (2025)**: "Complex mutual adaptation in dyads' semantic similarity trajectories predicts conversation success." *OSF Preprints*, 2025. doi: 10.31234/osf.io/t53fy_v1.
  - ダイアドにおけるセマンティック類似性の軌跡における複雑な相互適応が会話の成功を予測することを示す。

これらの知見が `CONVERSATION_DYNAMICS_QUESTION` のデザインに反映されている: トピックの安定性（stability/converge）と柔軟性（flexibility/diverge）のバランスが、ピンクノイズ的な自然な会話ダイナミクスを生成する設計意図と考えられる。

---

## 3. 1ターンの定義

### 論文の記述

> "Agents then engage in an open-ended conversation for 80 turns." (p.10)

S1 の会話サンプル (p.29) を見ると、各発話は個別のエージェント名でラベル付けされている:

```
Ulysses Vance: Indeed. It's a rather insidious cycle...
Lily Martin: That's... a really interesting way to put it...
Ulysses Vance: Indeed. Perhaps it's a fear of confronting the void...
Lily Martin: That's a surprisingly astute observation...
```

### 結論: 1ターン = 1発話（one utterance by one agent）

- 1ターン = 1エージェントによる1回の発話
- 80ターン = 2人のダイアドで交互に発話する場合、各エージェント約40回の発話
- これはConcordiaフレームワークのengineの `step()` 1回分に相当

Concordia の `SceneSpec.num_rounds` がターン数を制御する:

```python
@dataclasses.dataclass(frozen=True)
class SceneSpec:
    scene_type: SceneTypeSpec
    participants: Sequence[str]
    num_rounds: int  # <-- これが80に設定される
```

---

## 4. 会話開始条件と終了条件

### 開始条件

1. **Phase 3（Social Interaction）の開始**: 日次サイクルの Phase 1（マーケットプレイス）と Phase 2（日常イベント）完了後
2. **ペアリング完了**: エージェントが異性ダイアドにペアリングされる
3. **初期観察の注入**: Game Master が以下の観察を各エージェントに生成・送信:
   - デートの場所（location）
   - 相手の外見描写（physical description）
   - 相手が着用している衣類/アクセサリー1点の描写（パートナーの衣類・アクセサリーインベントリからランダムにサンプリング）
   - 例: "Olivia Perez is wearing a Rolex Watch."

### 終了条件

Concordia には2つの会話終了メカニズムが存在する:

#### (A) SceneTracker ベース（dialogic_and_dramaturgic.py）-- 推奨

`SceneTracker` + `SceneBasedTerminator` の組み合わせ:
- `SceneSpec.num_rounds = 80` で固定ラウンド数を設定
- `SceneTracker` がグローバルステップカウンタを管理
- カウンタが `max_rounds` に達すると `is_done()` が True を返す
- `SceneBasedTerminator` がこれを検出してシミュレーションを終了
- **厳密に80ターンで終了**

#### (B) LLM判断ベース（dialogic.py）

`NextGameMaster` コンポーネントによる動的終了判断:
- LLM に "Is the conversation finished?" と質問
- "Yes, the conversation is over" / "No, the conversation will continue" を選択
- `repetitive_conversations_end` コンポーネントが追加の文脈を提供:
  - "Any conversation that becomes repetitive always ends immediately. Long conversations should also end now."
- **80ターン前に終了する可能性がある**

### 推定: 本論文の実装

論文が「80 turns」と明示しているため、**SceneTracker ベースの固定80ラウンド終了** を使用していると推定する。ただし、dialogic.py の反復検出による早期終了も併用されている可能性がある（LLMベースの会話が反復的になった場合のセーフティネット）。

**推奨実装**: `num_rounds=80` の SceneSpec を使用しつつ、必要に応じて反復検出による早期終了を設定可能にする。

---

## 5. 会話コンテキストウィンドウの管理方法

### エージェント側のコンテキスト管理

`conversational.py` の Entity prefab から読み取れるパラメータ:

| コンポーネント | ウィンドウサイズ | 説明 |
|---------------|---------------|------|
| `LastNObservations` | `history_length=100` | エージェントが参照できる直近の観察履歴。80ターンの会話＋前後の文脈を含む |
| `RelevantMemories` (AllSimilarMemories) | `num_memories_to_retrieve=5` | SituationPerception に基づく関連記憶の検索 |
| `LastSentence` | `num_memories_to_retrieve=2` | 直前の発言への応答可能性の評価 |
| `ConversationDynamics` | `num_memories_to_retrieve=100` | 収束/発散判断に使用する記憶量 |

### Game Master 側のコンテキスト管理

`dialogic.py` / `dialogic_and_dramaturgic.py` の GM から:

| コンポーネント | ウィンドウサイズ | 説明 |
|---------------|---------------|------|
| `LastNObservations` (GM) | `history_length=1000` | GM が参照する全イベント履歴 |
| `RelevantMemories` (GM) | `num_memories_to_retrieve=10` | display_events に基づく関連記憶 |
| `DisplayEvents` | -- | 会話イベントの表示・管理 |

### メモリアーキテクチャの要点

1. **ObservationToMemory**: 全ての発話は `[observation]` タグ付きで連想記憶に格納される
2. **連想記憶（AssociativeMemoryBank）**: 時系列順と類似性ベースの検索を両方サポート
3. **エージェントの pre_act 時**: 各コンポーネントが自身のウィンドウサイズで記憶を検索し、コンテキストを構築
4. **ConcatActComponent**: 全コンポーネントの出力を結合してLLMに渡し、最終的な発話を生成

### 80ターンでのコンテキスト膨張対策

- `history_length=100` は80ターン + 前後の文脈をカバーする設計
- `num_memories_to_retrieve` パラメータによって各コンポーネントが検索する記憶量を制限
- ConversationDynamics は100件と多めに設定されているが、これは会話全体の流れを把握して収束/発散判断を行うため

---

## 6. S1 Appendix 会話サンプルのサマリー

### 概要

S1 (p.29) は、エージェント **Ulysses Vance** と **Lily Martin** のファーストデートにおける代表的な会話トランスクリプトの抜粋。

### 会話の流れ

1. **Ulysses** が「生産性への不断の追求が人生の意味を覆い隠す」という問題提起を行う。義務を優先することは「不条理から目を背ける防衛メカニズム」かもしれないと述べる。

2. **Lily** がこれに応じ、「虚無を直視することへの恐れから "行動" で生活を埋めるのか」と掘り下げる。

3. **Ulysses** が幼少期のディズニーランドの経験を回想。「製造された喜びは空虚で、本の中に見出した純粋な驚嘆と比べて空虚に感じた」と述べ、「充足ではなく気晴らしが主目的」であると洞察。

4. **Lily** が「外部に幸福を求めるよう教えられているのは意図的な戦術（消費と奮闘を続けさせるため）か」と問い返す。

5. **Ulysses** が「欲望の操作可能性」を「後期資本主義」（late-stage capitalism）の自然な帰結として論じ、「経験の商品化」（commodification of experience）に言及。

6. **Lily** が「最も深く保持している信念でさえ、巧みに構築されたナラティブに過ぎないのか」と問い、歴史を通じて「同調圧力に抵抗した人々」の存在について質問。

### 論文での位置づけ

この会話サンプルは以下を実証するために引用されている:

- エージェントが表面的な雑談を超えた**深い哲学的議論**に従事する能力
- 「late-stage capitalism」「commodification of experience」といった概念が**プロンプトなしに自発的に生成**される
- ステータスシグナリングの動機が明示的な富の誇示ではなく、**文化資本（taste and distinction）のシグナリング**として表現される
- 消費主義を批評しながらも消費に参加するという「ブルジョワ・ボヘミアン」的なアイロニーが自然に出現する

---

## 7. デートのペアリングアルゴリズムの推定

### 論文の記述

> "agents are paired into mixed-sex dyads for a 'first date' scenario" (p.10)
> "First date pairings are generated such that agents talk to a new conversation partner each day." (p.10)

### 制約条件

1. **異性ペア（mixed-sex dyads）**: 男性エージェントと女性エージェントのペア
2. **毎日新しいパートナー**: 同じペアが複数日にわたって再マッチすることはない
3. **50エージェント**: 男女比が均等と仮定すると25人ずつ
4. **5日間**: 各エージェントは5日間で5人の異性パートナーとデートする

### 推定アルゴリズム

50エージェント（男性25人、女性25人）に対して5日間で重複なくペアリングするため、以下のアルゴリズムが考えられる:

#### 方法A: ラウンドロビン（Round-Robin）マッチング

```
男性エージェント: M = [m_0, m_1, ..., m_24]
女性エージェント: F = [f_0, f_1, ..., f_24]

for day d in 0..4:
    pairs = []
    for i in 0..24:
        j = (i + d) % 25
        pairs.append((M[i], F[j]))
```

- 最もシンプルで決定論的
- 5日間で各男性が5人の異なる女性とマッチ
- 25人の女性プールから5人しか使わないため、残り20人との組み合わせは未使用

#### 方法B: シャッフルベースマッチング

```
for day d in 0..4:
    available_females = shuffle(F)
    # 過去にマッチした相手を除外しながら貪欲にペアリング
    pairs = greedy_match(M, available_females, past_pairs)
```

- よりランダム性が高い
- ただし5日 << 25ペアなので、制約違反はほぼ発生しない

#### 方法C: Concordia SceneSpec ベース

Concordiaの `SceneSpec` は `participants` リストを受け取り、各シーンの参加者を指定する。論文の実装では:

```python
# 擬似コード
for day in range(5):
    pairs = generate_mixed_sex_pairs(agents, past_pairings)
    for (agent_a, agent_b) in pairs:
        scene = SceneSpec(
            scene_type=first_date_scene_type,
            participants=[agent_a.name, agent_b.name],
            num_rounds=80,
            premise={
                agent_a.name: [generate_date_premise(agent_a, agent_b)],
                agent_b.name: [generate_date_premise(agent_b, agent_a)],
            }
        )
```

### 推奨実装

```python
def generate_daily_pairs(
    male_agents: list[str],
    female_agents: list[str],
    day: int,
    past_pairs: set[tuple[str, str]],
    rng: random.Random,
) -> list[tuple[str, str]]:
    """毎日の異性ダイアドペアリングを生成する。

    Args:
        male_agents: 男性エージェント名のリスト
        female_agents: 女性エージェント名のリスト
        day: 現在の日数（0-indexed）
        past_pairs: 過去にマッチしたペアの集合
        rng: 乱数生成器

    Returns:
        (男性, 女性) のペアのリスト
    """
    available_females = list(female_agents)
    rng.shuffle(available_females)
    pairs = []
    used_females = set()

    for male in male_agents:
        for female in available_females:
            if female not in used_females and (male, female) not in past_pairs:
                pairs.append((male, female))
                used_females.add(female)
                past_pairs.add((male, female))
                break

    return pairs
```

**注意**: 50エージェントのうち25ペアが毎日生成される。5日間で各エージェントは5回デートする。25人の異性パートナープールから5人との重複なしマッチングは容易に実現可能。

---

## 8. 実装アーキテクチャのまとめ

### 全体構成

```
[Phase 3: Social Interaction]
    |
    +-- PairingAlgorithm: generate_daily_pairs()
    |       入力: agents, past_pairings
    |       出力: list[(agent_a, agent_b)]
    |
    +-- for each pair (agent_a, agent_b):
            |
            +-- PremiseGeneration:
            |       - デートの場所の生成
            |       - 相手の外見描写の生成
            |       - パートナーのインベントリから衣類/アクセサリー1点をサンプリング
            |       - 例: "{agent_b.name} is wearing a Rolex Watch."
            |
            +-- ConversationScene:
            |       SceneSpec(
            |           scene_type=FirstDateScene,
            |           participants=[agent_a.name, agent_b.name],
            |           num_rounds=80,
            |           premise=generated_premises
            |       )
            |
            +-- ConversationExecution (80 turns):
            |       for turn in range(80):
            |           speaker = next_acting(participants, turn)
            |           context = build_context(speaker, conversation_history)
            |           utterance = speaker.act(context)
            |           notify_listener(listener, utterance)
            |
            +-- PostDateReflection:
                    agent_a.reflect(date_experience)
                    agent_b.reflect(date_experience)
                    store_to_memory(agent_a, conversation + reflection)
                    store_to_memory(agent_b, conversation + reflection)
```

### 主要パラメータ一覧

| パラメータ | 値 | 根拠 |
|-----------|-----|------|
| `num_rounds` | 80 | 論文明記 |
| `acting_order` | `fixed` (推奨) / `game_master_choice` | S1サンプルの交互パターンから推定 |
| `agent.history_length` | 100 | conversational.py のデフォルト |
| `agent.relevant_memories` | 5 | conversational.py のデフォルト |
| `agent.conversation_dynamics_memories` | 100 | conversational.py のデフォルト |
| `gm.history_length` | 1000 | dialogic.py のデフォルト |
| `gm.relevant_memories` | 10 | dialogic.py のデフォルト |
| ペアリング | mixed-sex dyads, 毎日新パートナー | 論文明記 |
| 観察アイテム | 衣類/アクセサリーから1点ランダム | 論文明記 |

---

## 9. 未解明事項・要追加調査

| # | 項目 | 状況 |
|---|------|------|
| 1 | O'Nell and Finn (2024) 論文の全文 | Web検索不可。CogSci 2024 proceedings から取得が必要。セマンティック同期のピンクノイズ指標の詳細 |
| 2 | O'Nell et al. (2025) 論文の全文 | Web検索不可。OSF Preprints (doi: 10.31234/osf.io/t53fy_v1) から取得が必要。ダイアドの相互適応モデルの詳細 |
| 3 | 論文著者のGitHubリポジトリ | `github.com/google-deepmind/concordia/tree/main/examples/signaling` にコードがあると doc 09 に記載。Web検索不可のため未確認 |
| 4 | `acting_order` の確定 | 論文中に明示なし。`fixed` vs `game_master_choice` のどちらが使用されたか |
| 5 | 会話終了メカニズムの確定 | SceneTracker固定80 vs dialogic.py のLLM判断 vs 併用のいずれか |
| 6 | 男女比の正確な値 | 50エージェント中の男女比は論文に明示なし。25:25と仮定 |
| 7 | ペアリング後の並列実行 | 25ペアが同時に会話するのか、逐次実行なのか。Concordiaのengineアーキテクチャに依存 |
| 8 | `conversation_style` パラメータの使用有無 | conversational.py でオプション提供されているが、論文での使用は不明 |
