"""Shared utilities for creating LLM adapters and embedders.

Centralises the boilerplate that would otherwise be duplicated across
runner scripts (verify_concordia.py, future experiment runners, etc.).
"""

import argparse
from collections.abc import Callable

import numpy as np
from concordia.language_model.language_model import LanguageModel


def create_model(api_type: str, model_name: str) -> LanguageModel:
    """Create an LLM adapter.

    Args:
        api_type: Backend identifier (e.g. "ollama", "openai", "gemini").
            Use "none" for a no-op debug model.
        model_name: Model name passed to the backend.

    Returns:
        A ``LanguageModel`` instance ready for ``sample_text`` / ``sample_choice``.
    """
    if api_type == "none":
        from concordia.language_model.no_language_model import NoLanguageModel

        return NoLanguageModel()

    if api_type == "openai":
        import os

        from dotenv import load_dotenv

        from status_signal_sim.config.openai_model import OpenAILanguageModel

        load_dotenv()
        return OpenAILanguageModel(
            model_name=model_name,
            api_key=os.getenv("OPENAI_API_KEY"),
        )

    from concordia.contrib.language_models import language_model_setup

    return language_model_setup(api_type=api_type, model_name=model_name)


def create_embedder() -> Callable[[str], np.ndarray]:
    """Create a sentence-transformers embedder function.

    Returns:
        A callable that maps a string to a normalised numpy embedding vector.
    """
    from sentence_transformers import SentenceTransformer

    st_model = SentenceTransformer("all-MiniLM-L6-v2")

    def _embed(text: str) -> np.ndarray:
        return st_model.encode(
            text, convert_to_numpy=True, normalize_embeddings=True
        )

    return _embed


def add_llm_args(parser: argparse.ArgumentParser) -> None:
    """Add common LLM-related CLI arguments to *parser*.

    Adds ``--api-type``, ``--model``, and ``--no-llm``.
    """
    parser.add_argument(
        "--api-type",
        default="ollama",
        choices=[
            "ollama",
            "openai",
            "gemini",
            "groq",
            "mistral",
            "vllm",
        ],
        help="LLM API type (default: ollama)",
    )
    parser.add_argument(
        "--model",
        default="gemma3:27b",
        help="Model name (default: gemma3:27b)",
    )
    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Run without an LLM (uses NoLanguageModel)",
    )


def model_from_args(args: argparse.Namespace) -> LanguageModel:
    """Create a ``LanguageModel`` from parsed CLI *args*.

    Handles the ``--no-llm`` flag automatically.
    """
    api_type = "none" if args.no_llm else args.api_type
    return create_model(api_type, args.model)
