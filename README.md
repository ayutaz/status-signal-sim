# Status-Signal-Sim

LLM-based multi-agent simulation reproducing **"A Generative Model of Conspicuous Consumption and Status Signaling"** (Cross et al., 2026, [arXiv:2603.13220v1](https://arxiv.org/abs/2603.13220v1)).

Built on [Concordia](https://github.com/google-deepmind/concordia) (`gdm-concordia`), this project investigates whether status signaling behavior **emerges endogenously** from social observation and predictive pattern completion among LLM agents.

## Core Hypothesis

> Social memory acts as a "weight of precedent," increasing the probability of signaling actions:
> `p(a_s | c, m_s) > p(a_s | c)`

Agents follow the **Theory of Appropriateness** (3-question logic: situation perception, self-perception, action decision) and accumulate memories through marketplace trading and social interactions (80-turn date conversations). Over time, conspicuous consumption and Veblen good effects are expected to emerge without explicit instruction.

## Architecture

```
50 LLM Consumer Agents
  ├── Marketplace (Simultaneous Engine + Clearing House)
  │     └── 14 goods across 4 categories × 3 quality tiers
  ├── Daily Events (3 observations/agent/day)
  ├── 80-Turn Date Conversations (visual observation of partner's items)
  └── Post-Date Reflections → Associative Memory Bank
```

## Project Structure

```
src/status_signal_sim/
├── agents/          # Entity builders (basic + conversational)
├── analysis/        # PED estimation, condition comparison, visualization
├── components/      # Daily events, food consumption, reflection, visual observation
├── config/          # Goods catalog, personas, experiment conditions, LLM config
├── environment/     # Market session, simulation loop, batch runner, conversation
├── runner_phase1.py # Minimal marketplace (5 agents, 1 category)
├── runner_phase2.py # Cognitive architecture + 5-day loop
├── runner_phase3.py # Social interaction (80-turn dates)
├── runner_phase4.py # Full-scale (50 agents, 3 conditions, 10 seeds)
├── runner_phase5a.py # Influencer intervention experiment
└── runner_phase5b.py # Non-monetary signaling (LA vs Kerala)
docs/                # Paper analysis and implementation specs
```

## Experimental Conditions

| Condition | Market | Daily Events | Dates | Prices |
|-----------|--------|-------------|-------|--------|
| Social Life | 5 rounds/day × 5 days | 3/agent/day | 80-turn/day | Dynamic |
| No Social Life | 25 rounds continuous | None | None | Dynamic |
| Fixed Price | 5 rounds/day × 5 days | 3/agent/day | 80-turn/day | Fixed |

## Setup

```bash
# Clone
git clone https://github.com/ayutaz/status-signal-sim.git
cd status-signal-sim

# Install dependencies (requires uv)
uv sync

# Create .env with your LLM API key
echo "OPENAI_API_KEY=sk-..." > .env
```

## Usage

```bash
# Phase 1: Quick marketplace test (5 agents, 3 rounds)
uv run python -m status_signal_sim.runner_phase1 --api-type openai --model gpt-4o-mini --n-rounds 3

# Phase 2: No-social-life condition (no dates)
uv run python -m status_signal_sim.runner_phase2 --api-type openai --model gpt-4o-mini --condition no_social_life

# Phase 3: Social-life with 80-turn dates (5 agents)
uv run python -m status_signal_sim.runner_phase3 --api-type openai --model gpt-4o-mini --condition social_life

# Phase 4: Full-scale batch (50 agents)
uv run python -m status_signal_sim.runner_phase4 --api-type openai --model gpt-4o-mini --conditions social_life --n-seeds 1 --n-days 1

# Dry-run (no LLM required)
uv run python -m status_signal_sim.runner_phase1 --no-llm
```

## Tech Stack

- **Python** 3.10+
- **Concordia** (`gdm-concordia>=2.4.0`) - Multi-agent simulation framework
- **LLM**: Any OpenAI-compatible API (tested with gpt-4o-mini), Ollama, Gemini
- **sentence-transformers** - Memory embedding (all-MiniLM-L6-v2)
- **scipy / matplotlib / seaborn** - Statistical analysis and visualization

## Tests

```bash
uv run pytest  # 89 tests
```

## References

- Cross, E. S., et al. (2026). "A Generative Model of Conspicuous Consumption and Status Signaling." *arXiv:2603.13220v1*.
- [Concordia Framework](https://github.com/google-deepmind/concordia) (Google DeepMind)
- [Original signaling example code](https://github.com/google-deepmind/concordia/tree/main/examples/signaling)

## License

This is a research reproduction project for academic purposes.
