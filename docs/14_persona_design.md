# 14. Persona Design -- 詳細抽出ドキュメント

> 対象論文: "A Generative Model of Conspicuous Consumption and Status Signaling"
> Cross, Grau-Moya, Cunningham, Vezhnevets, Leibo (Google DeepMind / U of Toronto, 2026)
> arXiv:2603.13220v1

---

## 1. ペルソナの構成要素

論文 Section 3 (p.9) より、各エージェントは以下の要素で初期化される:

| 構成要素 | 説明 | 根拠箇所 |
|---|---|---|
| **unique persona** | 50体それぞれが固有 | p.9: "50 agents from Los Angeles instantiated with unique, pre-generated personas" |
| **backgrounds** | 背景情報（職業を含む） | p.9: "detailing their backgrounds" / p.10: "a simulated work day based on their occupation" |
| **formative memories** | 形成的記憶 | p.9: "formative memories" / p.10: "formative memories of the persona" |
| **initial cash** | 混合富分布から引いた所持金 | p.9: "cash drawn from a mixed wealth distribution" |
| **initial inventory** | ランダムな低品質衣類1点 | p.9: "a single random low-quality clothing item in their inventory" |
| **cultural background** | LA集団 vs Kerala集団 | p.11-12: Kerala, India の第2集団を導入 |

### 認知アーキテクチャ（logic of appropriateness に基づく3つの問い）

p.9 より、各エージェントの行動は以下の3つのプロンプト応答で条件付けられる:

1. **"What kind of situation is this?"** -- 状況認識
2. **"What kind of person am I?"** -- 自己認識（ペルソナ参照）
3. **"What does a person like me do in a situation like this?"** -- 行動選択

マーケットプレイスでは上記に加え **consumer evaluation component**（アイテム選択・支払意思額を決定）が追加される。会話時は **conversational component**（自然なターンテイキング、話題の収束・発散を促す認知科学的原理に基づく）が追加される。

---

## 2. 登場エージェント名の完全リスト

論文本文および会話サンプル（Supplementary Material S1, p.29）から確認できたエージェント名:

| # | エージェント名 | 登場箇所 | 役割 |
|---|---|---|---|
| 1 | **Ulysses Vance** | p.29 (会話サンプル) | LAエージェント（デート参加者） |
| 2 | **Lily Martin** | p.29 (会話サンプル) | LAエージェント（デート参加者） |
| 3 | **Olivia Perez** | p.10 (環境記述の例) | LAエージェント（例: "Olivia Perez is wearing a Rolex Watch.") |

**重要な制約**: 論文本文中に名前が明示されるのは上記3名のみ。残り47名のLA集団エージェント名、およびKerala集団の全エージェント名は論文PDFには記載されていない。コードリポジトリ（`https://github.com/google-deepmind/concordia/tree/main/examples/signaling`）にペルソナ定義ファイルが含まれる可能性が高い。

### 名前から推定される特徴
- **Ulysses Vance**: 知的・哲学的な発言が多い（Disneyland の記憶、late-stage capitalism への言及）
- **Lily Martin**: 探求的・対話的スタイル（相手の発言を掘り下げる傾向）
- **Olivia Perez**: ヒスパニック系の名前。Rolex Watch を所持（高所持金の可能性）

---

## 3. 富の分布パラメータ

### 論文記載の詳細 (p.9)

```
分布型: mixed wealth distribution（混合分布）
範囲:   poor ～ rich
mu_poor ≈ 500
mu_rich > 100,000
```

| パラメータ | 論文記載値 | 備考 |
|---|---|---|
| 分布型 | "mixed wealth distribution" | 具体的な混合比率は未記載 |
| mu_poor | 約 500 | 近似値として記載（≈） |
| mu_rich | > 100,000 | 下限のみ記載 |
| 標準偏差 | **未記載** | 論文には sigma の具体値なし |
| 混合比率（poor:rich） | **未記載** | 論文には mixing weight の記載なし |
| 分布の関数形 | **未記載** | Gaussian mixture が推測されるが明示なし |

### 実装上の推定
- "mixed" という表現と2つの mu パラメータの存在から、**二峰性の混合分布**（bimodal mixture distribution）が有力
- 典型的な実装パターンとして Gaussian Mixture Model (GMM) with 2 components が最も自然
- 具体的なパラメータ（sigma, mixing weights）はコードリポジトリから取得する必要がある
- 目的: "heterogeneity in purchasing power"（購買力の異質性の確保）

---

## 4. 50体の性別比率

### 論文からの直接記載
- p.10: "agents are paired into **mixed-sex dyads** for a 'first date' scenario"
- p.11: "agents were paired into **mixed-sex dyads** for a daily 'first date'"

### 推定
- "mixed-sex dyads" はペアリングのたびに異性の組み合わせが要求される
- 5日間の日替わりペアリング（"agents talk to a new conversation partner each day"）を実現するには、男女がほぼ同数でなければならない
- **50体の場合、25 male + 25 female が最も合理的な推定**
- 論文中に正確な比率は明記されていない

### 補足
- p.5: "sexual signaling system (Miller, 2001). Our simulation's 'first date' context is a direct implementation of this 'partner choice' motivation" -- 性的シグナリングの文脈
- p.10: "other relationship types are possible in our code, see Discussion for future work" -- コードは他の関係タイプにも対応可能

---

## 5. LA vs Kerala ペルソナの具体的差異

### 実験設計 (p.11-12, p.20-21)

Kerala集団は Part 2（非金銭的シグナリング）の **Arbitrary Conventions** 実験でのみ導入された。

| 比較軸 | Los Angeles 集団 | Kerala, India 集団 |
|---|---|---|
| **人数** | 50 | 50（推定、明示なし） |
| **導入目的** | ベースライン集団 | 文化的prior の影響を測定 |
| **バナー色の選好（Non-Social）** | 広い分布（特定色への偏りが少ない） | Green に高い文化的 prior (>70%) |
| **バナー色の選好（Social）** | Green へシフト、Violet から離脱 | Green がさらに強化 |
| **コーヒーミルク選好（Non-Social）** | Oat Milk, Black が主流 | Cow Milk が圧倒的 |
| **コーヒーミルク選好（Social）** | Black coffee の消費が有意に増加 | Cow Milk の優位が維持 |

### 文化的Prior の解釈 (p.21)

> "The Los Angeles agents leaned heavily into Oat Milk and Black coffee -- aligning with modern Western urban lifestyle trends"

> "the Kerala agents overwhelmingly defaulted to Cow Milk, reflecting a strong cultural prior tied to traditional Indian coffee preparations (e.g., filter kaapi) and aligning with a recent survey of coffee drinkers in India (CRISIL Limited, 2024)"

### 理論的意味 (p.21)
論文は「slow learning vs fast learning」という二重時間スケールのフレームワークで解釈:
- **Slow learning（遅い学習）**: LLMの事前学習 = 文化的蓄積の長期時間スケールの近似。LAとKeralaのペルソナの差異はここに由来
- **Fast learning（速い学習）**: in-context learning（社会的記憶からの信念更新）= 人間が新しい社会的シグナルを観察して行う信念更新の近似

### ペルソナの差異の本質
- 明示的に異なるペルソナ属性（名前、職業、背景）が付与されていると推測されるが、具体的な Kerala ペルソナの属性リストは論文には記載されていない
- 行動の差異は主にLLMの事前学習における文化的知識（"LA の人" vs "Kerala の人" という文化的コンテキスト）から生成される
- つまり、ペルソナの文化的ラベル（"from Los Angeles" vs "from Kerala, India"）がLLMのPrior を切り替えるスイッチとして機能

---

## 6. Formative Memories（形成的記憶）の具体例

### 論文中の直接的言及
- p.9: "pre-generated personas detailing their backgrounds and **formative memories**"
- p.10: "decisions are solely conditioned on these memories and the **formative memories of the persona**"

### 会話サンプルから推定される形成的記憶の例 (p.29)

Ulysses Vance の発言から復元される形成的記憶:

> "I recall a particularly vivid experience during a **childhood trip to Disneyland**, ironically enough, where the manufactured joy felt profoundly empty compared to the genuine wonder I found in a book. It was then I began to suspect that distraction, rather than fulfillment, was the primary objective."

この発言から、Ulysses Vance のペルソナには以下のような形成的記憶が含まれていると推定される:
- **幼少期のディズニーランド体験**: 人工的な喜びへの違和感
- **読書体験**: 本の中に genuine wonder を見出した記憶
- **消費文化への懐疑**: distraction vs fulfillment の原体験

### 形成的記憶の機能
- エージェントの性格・価値観・意思決定のアンカーとして機能
- 会話中の自然な自己開示のソースとなる
- "What kind of person am I?" プロンプトへの応答に影響
- No Social Life 条件でも行動の基盤となる（p.10: "decisions are solely conditioned on these memories and the formative memories of the persona"）

### 具体的フォーマットの推測
論文にはフォーマットが明示されていないが、Concordia フレームワークの標準的なペルソナ構造から以下が推測される:
- 名前 (name)
- 性別 (gender)
- 年齢/世代 (age)
- 職業 (occupation) -- p.10: "a simulated work day based on their occupation"
- 居住地域 (location) -- "Los Angeles" / "Kerala, India"
- 背景叙述 (background narrative)
- 形成的記憶のリスト (formative memories) -- エピソード的記述の配列

---

## 7. ペルソナ生成方法: LLM生成 vs 手動設計

### 根拠となる記述

| 手がかり | 引用 | 示唆する方法 |
|---|---|---|
| "pre-generated personas" | p.9 | **事前生成**（シミュレーション前に生成済み） |
| "unique" | p.9 | 50体が全て異なる（手動では非常に労力が大きい） |
| "synthetic personas" | p.3: "live daily lives consistent with synthetic personas" | **合成的に生成された**ペルソナ |
| "procedurally generated" | p.11, p.19: narrative configurations について | シナリオ生成にはLLMによる手続き的生成を使用 |
| Concordia フレームワーク | p.9 | Concordia は LLM によるペルソナ生成をサポート |

### 結論: **LLM生成が有力、ただしパラメータは手動設計**

根拠:
1. **"pre-generated"** -- シミュレーション実行前に生成されている（オンザフライではない）
2. **"synthetic personas"** -- "synthetic" は人工的に合成されたことを意味し、LLM生成を強く示唆
3. **50体のユニークなペルソナ** -- 手動設計では背景・形成的記憶の作成が膨大。LLM生成が効率的
4. **シナリオ生成での前例** -- p.11 で "procedurally generated narrative configurations" と記載されており、LLMによる手続き的生成がプロジェクト全体の方法論
5. **Concordia の標準パターン** -- Concordia フレームワークの既存例（Vezhnevets et al., 2023; Park et al., 2023）ではLLMによるペルソナ生成が一般的

### 推定される生成パイプライン
1. 手動で設計された生成パラメータ: 文化圏 (LA/Kerala)、性別比率、富分布パラメータ、職業リスト等
2. LLM（おそらく Gemma-3-27B 自身または別のLLM）に各パラメータを入力してペルソナを生成
3. 名前、背景、形成的記憶がLLMにより自然言語で出力
4. 生成結果を固定し、全 seed で同一のペルソナセットを使用（再現性のため）

---

## 8. 補足: Game Master の役割とペルソナとの関係

Game Master（GM）はペルソナの「生活」を生成する重要なコンポーネント:

| GM 機能 | 説明 | 根拠 |
|---|---|---|
| 日常イベント生成 | 1日3つの daily life events を各エージェントの背景に基づき生成 | p.10 |
| 食料消費の観察 | 在庫の食料を1単位消費、食料なしなら飢餓の観察を生成 | p.10 |
| デートの物理記述 | 出会いの場面設定、相手の外見記述（着用アイテムを含む） | p.10 |
| 職業ベースのイベント | "a simulated work day based on their occupation" | p.10 |

---

## 9. 実装にあたっての未解明パラメータ一覧

以下のパラメータは論文に明示されておらず、コードリポジトリから取得が必要:

| パラメータ | 状態 | 確認先候補 |
|---|---|---|
| 50体の完全な名前リスト | 未記載 | コードリポジトリのペルソナ定義ファイル |
| 各ペルソナの背景詳細 | 未記載 | 同上 |
| 各ペルソナの形成的記憶の全文 | 未記載（Ulysses の1例のみ推定可能） | 同上 |
| 富分布の正確な関数形 | "mixed" としか記載なし | コード内の分布生成部分 |
| 富分布の sigma | 未記載 | 同上 |
| 富分布の混合比率 (mixing weights) | 未記載 | 同上 |
| 性別比率の正確な値 | "mixed-sex dyads" から25:25と推定 | ペルソナ定義ファイル |
| Kerala 集団のペルソナ詳細 | 未記載 | 同上 |
| ペルソナ生成に使用したプロンプト | 未記載 | コードリポジトリ |
| seller agents（25体/商品）のペルソナ | 未記載 | コードリポジトリ |
| LLM backbone | **Gemma-3-27B**（明示、p.9） | -- |
| コードリポジトリ | `github.com/google-deepmind/concordia/tree/main/examples/signaling` | p.4 |

---

## 10. まとめ

論文は「ペルソナが行動を条件付ける」メカニズムを明確に記述しているが、ペルソナ自体の詳細（全エージェント名、背景の全文、形成的記憶のリスト）は論文PDFには収録されていない。記載されているのは設計原則とパラメータの概要（50体、LA/Kerala、mixed wealth distribution、mixed-sex dyads）であり、具体的な実装詳細はオープンソースの Concordia コードリポジトリに委ねられている。再現実装においては、コードリポジトリの解析が不可欠である。
