#!/usr/bin/env python3
"""Phase 0: Concordia環境検証スクリプト

LLM接続 + AssociativeMemoryBank + basic.Entity の動作確認。

使い方:
    # LLMなしでメモリ・埋め込みのみテスト
    python scripts/verify_concordia.py --no-llm

    # Ollama (デフォルト: gemma3:27b)
    uv add ollama
    python scripts/verify_concordia.py

    # Ollama (カスタムモデル)
    python scripts/verify_concordia.py --api-type ollama --model llama3

    # OpenAI
    uv add openai
    OPENAI_API_KEY=sk-... python scripts/verify_concordia.py --api-type openai --model gpt-4o-mini
"""

import argparse
import sys
import traceback

import numpy as np


def create_embedder():
    """sentence-transformers ベースの埋め込み関数を作成。"""
    print("  Loading sentence-transformers model (all-MiniLM-L6-v2)...")
    from sentence_transformers import SentenceTransformer

    st_model = SentenceTransformer("all-MiniLM-L6-v2")

    def embedder(text: str) -> np.ndarray:
        return st_model.encode(text, convert_to_numpy=True, normalize_embeddings=True)

    vec = embedder("test")
    print(f"  Embedding dim: {vec.shape[0]}")
    return embedder


def create_model(api_type: str, model_name: str):
    """LLM アダプタを作成 (language_model_setup 経由)。"""
    if api_type == "none":
        from concordia.language_model.no_language_model import NoLanguageModel

        print("  Using NoLanguageModel (dry-run mode)")
        return NoLanguageModel()

    print(f"  Creating LLM adapter: api_type={api_type}, model={model_name}")
    from concordia.contrib.language_models import language_model_setup

    return language_model_setup(api_type=api_type, model_name=model_name)


# ---------------------------------------------------------------------------
# Test 1: LLM接続
# ---------------------------------------------------------------------------
def test_llm(model, *, is_dry_run: bool = False) -> bool:
    print("=" * 60)
    print("Test 1: LLM接続テスト")
    print("=" * 60)

    if is_dry_run:
        print("  (dry-run: NoLanguageModel を使用)")

    # sample_text
    response = model.sample_text("Say hello in one sentence.")
    print(f"  sample_text: {response[:200]!r}")
    if not is_dry_run:
        assert len(response) > 0, "sample_text returned empty string"
    print("  -> sample_text OK")

    # sample_choice
    idx, choice, info = model.sample_choice(
        "Pick a color:", ["Red", "Blue", "Green"]
    )
    print(f"  sample_choice: index={idx}, choice={choice!r}")
    assert choice in ("Red", "Blue", "Green"), f"Unexpected choice: {choice}"
    print("  -> sample_choice OK")

    print()
    return True


# ---------------------------------------------------------------------------
# Test 2: AssociativeMemoryBank
# ---------------------------------------------------------------------------
def test_memory(embedder) -> bool:
    from concordia.associative_memory.basic_associative_memory import (
        AssociativeMemoryBank,
    )

    print("=" * 60)
    print("Test 2: AssociativeMemoryBank テスト")
    print("=" * 60)

    bank = AssociativeMemoryBank(
        sentence_embedder=embedder, allow_duplicates=False
    )

    # 記憶追加
    bank.add("Alice bought a Rolex watch at the market.")
    bank.add("Bob ordered a street taco for lunch.")
    bank.add("Carol is wearing an expensive Armani suit.")
    print(f"  Added 3 memories, total: {len(bank)}")
    assert len(bank) == 3, f"Expected 3, got {len(bank)}"

    # コサイン類似度検索
    results = bank.retrieve_associative("luxury fashion items", k=2)
    print("  retrieve_associative('luxury fashion items', k=2):")
    for r in results:
        print(f"    - {r}")
    assert len(results) == 2
    print("  -> retrieve_associative OK")

    # recency 検索
    recent = bank.retrieve_recent(k=1)
    print(f"  retrieve_recent(k=1): {recent}")
    assert len(recent) == 1
    print("  -> retrieve_recent OK")

    # 状態シリアライズ
    state = bank.get_state()
    bank2 = AssociativeMemoryBank(sentence_embedder=embedder)
    bank2.set_state(state)
    assert len(bank2) == 3, "State restoration failed"
    print("  -> get_state / set_state OK")

    print()
    return True


# ---------------------------------------------------------------------------
# Test 3: basic.Entity observe -> act サイクル
# ---------------------------------------------------------------------------
def test_entity(model, embedder, *, is_dry_run: bool = False) -> bool:
    from concordia.associative_memory.basic_associative_memory import (
        AssociativeMemoryBank,
    )
    from concordia.prefabs.entity.basic import Entity
    from concordia.typing.entity import ActionSpec, OutputType

    print("=" * 60)
    print("Test 3: basic.Entity observe -> act サイクル")
    print("=" * 60)

    if is_dry_run:
        print("  (dry-run: NoLanguageModel を使用、応答は空文字列)")

    memory_bank = AssociativeMemoryBank(sentence_embedder=embedder)

    entity_prefab = Entity(
        params={
            "name": "TestAgent",
            "goal": "Explore the marketplace and find good deals on accessories.",
        }
    )
    agent = entity_prefab.build(model=model, memory_bank=memory_bank)
    print(f"  Built entity: {agent.name}")

    # observe
    observation = (
        "You are at a bustling marketplace. "
        "Sellers are advertising Rolex watches for $8000, "
        "Longchamp bags for $150, and Beanie Babies for $9. "
        "You have $500 in cash."
    )
    agent.observe(observation)
    print("  -> observe() OK")

    # act
    action_spec = ActionSpec(
        call_to_action=(
            "What does TestAgent do next at the marketplace? "
            "Respond with a short action."
        ),
        output_type=OutputType.FREE,
    )
    action = agent.act(action_spec)
    print(f"  act() response: {action[:300]!r}")
    if not is_dry_run:
        assert len(action) > 0, "act() returned empty string"
    print("  -> act() OK")

    # 記憶の蓄積確認
    n_memories = len(memory_bank)
    print(f"  Memories in bank after cycle: {n_memories}")
    assert n_memories > 0, "No memories accumulated"
    print("  -> Memory accumulation OK")

    print()
    return True


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    parser = argparse.ArgumentParser(description="Concordia 環境検証")
    parser.add_argument(
        "--api-type",
        default="ollama",
        choices=["ollama", "openai", "gemini", "groq", "mistral", "vllm"],
        help="LLM API type (default: ollama)",
    )
    parser.add_argument(
        "--model", default="gemma3:27b", help="Model name (default: gemma3:27b)"
    )
    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="LLMなしで実行 (NoLanguageModel使用)",
    )
    args = parser.parse_args()

    print("=" * 60)
    print("  Status-Signal-Sim: Phase 0 環境検証")
    print("=" * 60)
    print()

    is_dry_run = args.no_llm
    results = {}

    # Embedder
    try:
        embedder = create_embedder()
        print()
    except Exception as e:
        print(f"\nFATAL: Embedder の作成に失敗: {e}")
        traceback.print_exc()
        sys.exit(1)

    # LLM
    try:
        api_type = "none" if is_dry_run else args.api_type
        model = create_model(api_type, args.model)
        print()
    except ImportError as e:
        print(f"\nERROR: LLM クライアントパッケージが未インストール: {e}")
        print(f"  -> 'uv add {args.api_type}' を実行してください")
        print(f"  -> または '--no-llm' フラグでLLMなしテストを実行できます")
        sys.exit(1)
    except Exception as e:
        print(f"\nFATAL: LLM アダプタの作成に失敗: {e}")
        traceback.print_exc()
        sys.exit(1)

    # Test 1: LLM
    try:
        results["LLM"] = test_llm(model, is_dry_run=is_dry_run)
    except Exception as e:
        print(f"  FAIL: {e}")
        traceback.print_exc()
        results["LLM"] = False

    # Test 2: Memory
    try:
        results["Memory"] = test_memory(embedder)
    except Exception as e:
        print(f"  FAIL: {e}")
        traceback.print_exc()
        results["Memory"] = False

    # Test 3: Entity
    try:
        results["Entity"] = test_entity(model, embedder, is_dry_run=is_dry_run)
    except Exception as e:
        print(f"  FAIL: {e}")
        traceback.print_exc()
        results["Entity"] = False

    # Summary
    print("=" * 60)
    print("  検証結果サマリー")
    print("=" * 60)
    all_passed = True
    for name, passed in results.items():
        status = "PASS" if passed else "FAIL"
        print(f"  {name}: {status}")
        if not passed:
            all_passed = False

    print()
    if is_dry_run:
        print("  (dry-run モード: LLM応答は検証していません)")
    if all_passed:
        print("  Phase 0 環境検証: 全テスト成功!")
    else:
        print("  Phase 0 環境検証: 一部テスト失敗")
    print("=" * 60)
    sys.exit(0 if all_passed else 1)


if __name__ == "__main__":
    main()
