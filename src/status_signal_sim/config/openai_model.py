"""OpenAI language model adapter compatible with non-reasoning models.

The upstream Concordia GPT adapter (gdm-concordia >=2.4) passes
``reasoning_effort`` and ``verbosity`` to the Chat Completions API,
which only GPT-5 style models accept.  This thin wrapper drops those
unsupported kwargs so that gpt-4o-mini / gpt-4o / gpt-4.1 etc. work.
"""

import logging
import time
from collections.abc import Collection, Sequence
from typing import override

from concordia.language_model import language_model
from concordia.utils import measurements as measurements_lib
from openai import OpenAI

_MAX_MULTIPLE_CHOICE_ATTEMPTS = 20
_MAX_RETRIES = 3
_LOG = logging.getLogger(__name__)


class OpenAILanguageModel(language_model.LanguageModel):
    """OpenAI Chat Completions adapter for Concordia."""

    def __init__(
        self,
        model_name: str,
        *,
        api_key: str | None = None,
        measurements: measurements_lib.Measurements | None = None,
        channel: str = language_model.DEFAULT_STATS_CHANNEL,
    ):
        self._model_name = model_name
        self._measurements = measurements
        self._channel = channel
        self._client = OpenAI(api_key=api_key)

    # ------------------------------------------------------------------ #
    #  Core sampling
    # ------------------------------------------------------------------ #

    def _call(
        self,
        prompt: str,
        *,
        max_tokens: int = language_model.DEFAULT_MAX_TOKENS,
        temperature: float = language_model.DEFAULT_TEMPERATURE,
        timeout: float = language_model.DEFAULT_TIMEOUT_SECONDS,
        seed: int | None = None,
    ) -> str:
        # Sanitise: remove null bytes / surrogates and truncate to stay
        # within model context.  gpt-4o-mini supports 128k tokens (~400k
        # chars).  We cap at 300k chars to leave room for response.
        clean_prompt = prompt.replace("\x00", "")
        _MAX_PROMPT_CHARS = 300_000
        if len(clean_prompt) > _MAX_PROMPT_CHARS:
            _LOG.warning(
                "Truncating prompt from %d to %d chars",
                len(clean_prompt), _MAX_PROMPT_CHARS,
            )
            clean_prompt = clean_prompt[-_MAX_PROMPT_CHARS:]

        messages = [
            {
                "role": "system",
                "content": (
                    "You always continue input provided "
                    "by the user and you never repeat what "
                    "the user already said."
                ),
            },
            {
                "role": "user",
                "content": "Question: Is Jake a turtle?\nAnswer: Jake is ",
            },
            {"role": "assistant", "content": "not a turtle."},
            {
                "role": "user",
                "content": (
                    "Question: What is Priya doing right now?\nAnswer: "
                    "Priya is currently "
                ),
            },
            {"role": "assistant", "content": "sleeping."},
            {"role": "user", "content": clean_prompt},
        ]

        for attempt in range(_MAX_RETRIES):
            try:
                response = self._client.chat.completions.create(
                    model=self._model_name,
                    messages=messages,
                    temperature=temperature,
                    max_completion_tokens=max_tokens,
                    timeout=timeout,
                    seed=seed,
                )
                text = response.choices[0].message.content
                if self._measurements is not None:
                    self._measurements.publish_datum(
                        self._channel, {"raw_text_length": len(text)}
                    )
                return text
            except Exception as e:
                _LOG.warning("OpenAI API error (attempt %d/%d): %s",
                             attempt + 1, _MAX_RETRIES, e)
                if attempt + 1 >= _MAX_RETRIES:
                    raise
                # On 400 errors (bad JSON payload), aggressively trim prompt
                if "400" in str(e) and len(messages[-1]["content"]) > 50_000:
                    trimmed = messages[-1]["content"][-100_000:]
                    messages[-1]["content"] = trimmed
                    _LOG.warning("Trimmed prompt to %d chars for retry",
                                 len(trimmed))
                time.sleep(2 ** attempt)

        # Unreachable, but keeps type checkers happy
        raise RuntimeError("Exhausted retries")

    # ------------------------------------------------------------------ #
    #  LanguageModel ABC
    # ------------------------------------------------------------------ #

    @override
    def sample_text(
        self,
        prompt: str,
        *,
        max_tokens: int = language_model.DEFAULT_MAX_TOKENS,
        terminators: Collection[str] = language_model.DEFAULT_TERMINATORS,
        temperature: float = language_model.DEFAULT_TEMPERATURE,
        top_p: float = language_model.DEFAULT_TOP_P,
        top_k: int = language_model.DEFAULT_TOP_K,
        timeout: float = language_model.DEFAULT_TIMEOUT_SECONDS,
        seed: int | None = None,
    ) -> str:
        del terminators, top_p, top_k  # unused
        return self._call(
            prompt,
            max_tokens=max_tokens,
            temperature=temperature,
            timeout=timeout,
            seed=seed,
        )

    @override
    def sample_choice(
        self,
        prompt: str,
        responses: Sequence[str],
        *,
        seed: int | None = None,
    ) -> tuple[int, str, dict[str, float]]:
        choice_prompt = (
            prompt
            + "\nRespond EXACTLY with one of the following strings:\n"
            + "\n".join(responses)
            + "."
        )

        answer = ""
        for attempts in range(_MAX_MULTIPLE_CHOICE_ATTEMPTS):
            answer = self._call(choice_prompt, temperature=1.0, seed=seed)
            try:
                idx = responses.index(answer)
            except ValueError:
                continue
            else:
                if self._measurements is not None:
                    self._measurements.publish_datum(
                        self._channel, {"choices_calls": attempts}
                    )
                return idx, responses[idx], {}

        raise language_model.InvalidResponseError(
            f"Too many multiple choice attempts. Last attempt: {answer}"
        )
