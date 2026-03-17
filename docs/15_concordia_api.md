# Concordia Framework API Reference (gdm-concordia)

> Investigated from `gdm-concordia` package installed via PyPI.
> Package location: `.venv/Lib/site-packages/concordia/`
> No `examples/signaling` directory found in the installed package.
> GitHub clone was not performed (permission issue); the package itself contains no signaling-specific code.

---

## 1. Package Structure Overview

```
concordia/
  agents/                  # EntityAgent, EntityAgentWithLogging
  associative_memory/      # AssociativeMemoryBank (embedding-based retrieval)
  components/
    agent/                 # ContextComponents for agents
    game_master/           # ContextComponents for GMs (event resolution, payoff, etc.)
  contrib/
    components/            # Community-contributed components
    language_models/       # LLM adapters (OpenAI, Gemini, Ollama, Groq, etc.)
    prefabs/               # Additional prefab entities/GMs
  document/                # InteractiveDocument (prompt construction)
  environment/
    engine.py              # Engine base class
    engines/               # Sequential, Simultaneous, Asynchronous engines
    scenes/                # (empty __init__)
    step_controller.py     # StepController for step-by-step control
  language_model/          # LanguageModel ABC, NoLanguageModel, wrappers
  prefabs/
    entity/                # Pre-built entity archetypes (basic, rational, puppet, etc.)
    game_master/           # Pre-built GM archetypes (generic, game_theoretic, etc.)
    simulation/            # Simulation orchestrator (generic, questionnaire)
  testing/                 # Test utilities
  typing/                  # Core type definitions (Entity, EntityComponent, Scene, etc.)
  utils/                   # Concurrency, measurements, logging helpers
```

---

## 2. Core Type Hierarchy

### 2.1 Entity (concordia.typing.entity)

```python
class Entity(ABC):
    name: str              # cached_property, abstract
    def act(action_spec: ActionSpec) -> str    # Return action string
    def observe(observation: str) -> None      # Receive observation

class EntityWithLogging(Entity):
    def get_last_log() -> dict[str, Any]
```

### 2.2 ActionSpec

```python
@dataclasses.dataclass(frozen=True)
class ActionSpec:
    call_to_action: str          # Prompt template ({name} is replaced)
    output_type: OutputType      # FREE, CHOICE, FLOAT, or GM-specific types
    options: Sequence[str] = ()  # Required if CHOICE
    tag: str | None = None       # e.g. 'action', 'speech'
```

**OutputType enum:**
- Player types: `FREE`, `CHOICE`, `FLOAT`
- GM types: `MAKE_OBSERVATION`, `NEXT_ACTING`, `NEXT_ACTION_SPEC`, `RESOLVE`, `TERMINATE`, `NEXT_GAME_MASTER`, `SKIP_THIS_STEP`

### 2.3 EntityComponent (concordia.typing.entity_component)

```python
class Phase(Enum):
    READY -> PRE_ACT | PRE_OBSERVE
    PRE_ACT -> POST_ACT -> UPDATE -> READY
    PRE_OBSERVE -> POST_OBSERVE -> UPDATE -> READY

class BaseComponent(ABC):
    def set_entity(entity)
    def get_entity() -> EntityWithComponents
    def get_state() -> ComponentState
    def set_state(state)

class ContextComponent(BaseComponent):
    """Attached to an entity; provides context for act/observe cycles."""
    def pre_act(action_spec) -> str        # Return context for action
    def post_act(action_attempt) -> str    # Informed of action taken
    def pre_observe(observation) -> str    # Process observation
    def post_observe() -> str              # Post-observation hook
    def update() -> None                   # Flush caches, commit to memory

class ActingComponent(BaseComponent, ABC):
    """Single privileged component that decides the action."""
    def get_action_attempt(context: ComponentContextMapping, action_spec) -> str

class ContextProcessorComponent(BaseComponent, ABC):
    """Processes combined contexts from all ContextComponents."""
    def pre_act(contexts) / post_act(contexts) / pre_observe(contexts) / post_observe(contexts)
```

---

## 3. Agent Construction Pattern

### 3.1 EntityAgent (concordia.agents.entity_agent)

```python
agent = EntityAgent(
    agent_name="Alice",
    act_component=<ActingComponent>,           # Decides action (e.g. ConcatActComponent)
    context_processor=<ContextProcessorComponent | None>,  # Optional
    context_components={                        # Named ContextComponents
        "Instructions": instructions,
        "__memory__": memory,
        "__observation__": observation,
        "SituationPerception": situation_perception,
        ...
    },
)
```

**Lifecycle per `act()` call:**
1. `PRE_ACT`: All context_components.pre_act(action_spec) called **in parallel**
2. context_processor.pre_act(contexts)
3. act_component.get_action_attempt(contexts, action_spec) -> action string
4. `POST_ACT`: All context_components.post_act(action_attempt) called in parallel
5. context_processor.post_act(contexts)
6. `UPDATE`: All context_components.update() called in parallel
7. Back to `READY`

**Lifecycle per `observe()` call:**
1. `PRE_OBSERVE`: All context_components.pre_observe(observation) in parallel
2. context_processor.pre_observe(contexts)
3. `POST_OBSERVE`: All context_components.post_observe() in parallel
4. context_processor.post_observe(contexts)
5. `UPDATE`: All update() calls
6. Back to `READY`

### 3.2 Standard ActingComponent: ConcatActComponent

```python
from concordia.components.agent.concat_act_component import ConcatActComponent

act_component = ConcatActComponent(
    model=model,                          # LanguageModel instance
    component_order=["Instructions", "Observation", ...],  # Order of context assembly
    prefix_entity_name=True,              # Prefix "{name} " to FREE responses
    randomize_choices=True,               # Shuffle CHOICE options
)
```

Concatenates all non-empty pre_act outputs in `component_order`, then asks the LLM to produce an action.

### 3.3 Prefab Entity Examples

| Prefab | File | Description |
|--------|------|-------------|
| `basic.Entity` | `prefabs/entity/basic.py` | Three key questions: situation, self-perception, person-by-situation |
| `rational.Entity` | `prefabs/entity/rational.py` | Goal-oriented: available options + best option perception |
| `minimal.Entity` | `prefabs/entity/minimal.py` | Minimal components |
| `puppet.Entity` | `prefabs/entity/puppet.py` | Scripted/controlled agent |
| `conversational.Entity` | `prefabs/entity/conversational.py` | Dialogue-focused |
| `basic_with_plan.Entity` | `prefabs/entity/basic_with_plan.py` | Basic + planning component |
| `basic_scripted.Entity` | `prefabs/entity/basic_scripted.py` | Semi-scripted |

**Typical `basic.Entity` components:**
```
Instructions          -- Role-play prompt
ObservationToMemory   -- Saves observations to memory
SelfPerception        -- "What kind of person am I?"
SituationPerception   -- "What situation am I in?"
PersonBySituation     -- "What would a person like me do here?"
__observation__       -- LastNObservations (recent event log)
__memory__            -- AssociativeMemory (embedding-backed)
[Goal]                -- Constant (optional, if goal provided)
```

---

## 4. Memory System

### 4.1 AssociativeMemoryBank (concordia.associative_memory.basic_associative_memory)

Low-level storage backed by a pandas DataFrame + embedding vectors.

```python
bank = AssociativeMemoryBank(
    sentence_embedder=embedder_fn,   # Callable[[str], np.ndarray]
    allow_duplicates=False,          # True for GM memories (same events recur)
)

bank.add("Alice saw the sunset.")                       # Add single memory
bank.extend(["Memory 1", "Memory 2"])                   # Add multiple
bank.retrieve_associative(query="sunset", k=5)          # Cosine similarity top-k
bank.retrieve_recent(k=5)                               # Most recent k
bank.scan(selector_fn=lambda s: "Alice" in s)           # Filter by predicate
bank.get_all_memories_as_text() -> Sequence[str]        # All memories
bank.get_data_frame() -> pd.DataFrame                   # Raw DataFrame
bank.set_embedder(embedder_fn)                          # Change embedder
bank.get_state() / bank.set_state(state)                # Serialization
```

### 4.2 Memory Component (concordia.components.agent.memory)

Wraps AssociativeMemoryBank as a ContextComponent with buffered writes.

```python
from concordia.components.agent.memory import AssociativeMemory, ListMemory

# AssociativeMemory -- uses embedding-based retrieval
memory = AssociativeMemory(memory_bank=bank)
memory.add("text")                         # Buffered (flushed on update())
memory.extend(["a", "b"])                  # Buffered
memory.retrieve_associative("query", 5)    # Cosine similarity
memory.retrieve_recent(5)                  # Most recent
memory.scan(lambda s: "tag" in s)          # Predicate filter
memory.get_all_memories_as_text()          # All memories
memory.get_raw_memory() -> pd.DataFrame    # Raw data

# ListMemory -- simple list, no embeddings needed
list_mem = ListMemory(memory_bank=["initial memory"])
```

**Key constant:** `DEFAULT_MEMORY_COMPONENT_KEY = '__memory__'`

### 4.3 Observation Components

```python
# Saves observations to memory with [observation] tag
ObservationToMemory(memory_component_key='__memory__')

# Returns last N observations (filtered by [observation] tag)
LastNObservations(
    history_length=1_000_000,
    memory_component_key='__memory__',
    pre_act_label='Observations ...',
)

# Returns only observations since last pre_act call
ObservationsSinceLastPreAct(...)
```

### 4.4 Memory Query Components

```python
# Retrieve memories similar to other components' states
AllSimilarMemories(
    model=model,
    components=["display_events"],        # Keys of components to summarize
    num_memories_to_retrieve=5,
    pre_act_label="Relevant memories",
)

# Ask a question conditioned on recent memories
QuestionOfRecentMemories(
    model=model,
    pre_act_label="...",
    question="What would {agent_name} do?",
    answer_prefix="{agent_name} would ",
    add_to_memory=False,
    memory_tag="[reflection]",
    components=["SituationPerception"],   # Other components to condition on
    num_memories_to_retrieve=25,
)

# Convenience subclasses:
SelfPerception(model=..., ...)           # "What kind of person is {agent_name}?"
SituationPerception(model=..., ...)      # "What situation is {agent_name} in?"
PersonBySituation(model=..., ...)        # "What would a person like {agent_name} do?"
AvailableOptionsPerception(model=..., ...)
BestOptionPerception(model=..., ...)
```

---

## 5. GameMaster Configuration

A GameMaster is an EntityAgent whose components handle the simulation loop.

### 5.1 GM Component Types

| Component | Key | Role |
|-----------|-----|------|
| `Instructions` | `instructions` | System-level rules for the GM |
| `PlayerCharacters` | `player_characters` | List of player names |
| `MakeObservation` | `__make_observation__` | Generates per-player observations |
| `NextActing` | `__next_acting__` | Decides which player acts next |
| `NextActionSpec` | `__next_action_spec__` | Decides action type for that player |
| `EventResolution` | `__resolution__` | Converts putative events to actual events |
| `DisplayEvents` | `display_events` | Formats event history for context |
| `SceneTracker` | (varies) | Manages scene transitions |
| `PayoffMatrix` | `payoff_matrix` | Computes game-theoretic payoffs |
| `Terminate` | `__terminate__` | Decides when simulation ends |
| `SwitchAct` | (act component) | Routes GM action based on OutputType |

### 5.2 Generic GM Prefab (concordia.prefabs.game_master.generic)

```python
from concordia.prefabs.game_master.generic import GameMaster as GenericGM

gm_prefab = GenericGM(
    params={
        'name': 'default rules',
        'acting_order': 'game_master_choice',  # or 'fixed', 'random'
        'extra_event_resolution_steps': '',
        'extra_components': {},
    },
    entities=entity_list,  # List of EntityAgentWithLogging
)
gm = gm_prefab.build(model=model, memory_bank=gm_memory_bank)
```

### 5.3 Game-Theoretic GM (concordia.prefabs.game_master.game_theoretic_and_dramaturgic)

For matrix games / repeated games with payoff structures:

```python
from concordia.prefabs.game_master.game_theoretic_and_dramaturgic import GameMaster

gm_prefab = GameMaster(
    params={
        'name': 'decision rules',
        'scenes': [SceneSpec(...)],          # Scene definitions
        'action_to_scores': my_payoff_fn,    # Mapping[str,str] -> Mapping[str,float]
        'scores_to_observation': my_obs_fn,  # Mapping[str,float] -> Mapping[str,str]
    },
    entities=entity_list,
)
```

### 5.4 PayoffMatrix Component

```python
from concordia.components.game_master.payoff_matrix import PayoffMatrix

payoff = PayoffMatrix(
    model=model,
    acting_player_names=["Alice", "Bob"],
    action_to_scores=lambda joint_action: {"Alice": ..., "Bob": ...},
    scores_to_observation=lambda scores: {"Alice": "You earned...", "Bob": "..."},
    verbose=True,
)
```

### 5.5 Scene System (concordia.typing.scene)

```python
@dataclasses.dataclass(frozen=True)
class SceneTypeSpec:
    name: str
    game_master_name: str | None
    action_spec: ActionSpec | Mapping[str, ActionSpec] | None  # Per-player or shared
    default_premise: Mapping[str, Sequence[str]] | None

@dataclasses.dataclass(frozen=True)
class SceneSpec:
    scene_type: SceneTypeSpec
    participants: Sequence[str]       # Player names in this scene
    num_rounds: int
    start_time: datetime | None
    premise: Mapping[str, Sequence[str]] | None
```

---

## 6. Simulation Orchestration

### 6.1 Engine (concordia.environment.engine)

```python
class Engine(ABC):
    def make_observation(game_master, entity) -> str
    def next_acting(game_master, entities) -> (Entity, ActionSpec)
    def resolve(game_master, event) -> None
    def terminate(game_master) -> bool
    def next_game_master(game_master, game_masters) -> Entity
    def run_loop(game_masters, entities, premise, max_steps, verbose, log, ...)
```

Available engines:
- `concordia.environment.engines.sequential.Sequential` -- Turn-based (default)
- `concordia.environment.engines.simultaneous.Simultaneous` -- All act at once
- `concordia.environment.engines.asynchronous.Asynchronous` -- Async

### 6.2 Sequential Engine Loop

```
while not terminate() and steps < max_steps:
    game_master = next_game_master(current_gm, all_gms)
    for entity in entities (parallel):
        observation = make_observation(gm, entity)
        entity.observe(observation)
    next_entity, action_spec = next_acting(gm, entities)
    action = next_entity.act(action_spec)
    resolve(gm, action)    # gm.observe(putative) -> gm.act(RESOLVE) -> gm.observe(event)
    steps += 1
```

### 6.3 Simulation Prefab (concordia.prefabs.simulation.generic)

```python
from concordia.prefabs.simulation.generic import Simulation
from concordia.typing.prefab import Config, InstanceConfig, Role

config = Config(
    prefabs={
        'basic_entity': basic.Entity(),
        'generic_gm': generic.GameMaster(),
    },
    instances=[
        InstanceConfig(prefab='basic_entity', role=Role.ENTITY,
                       params={'name': 'Alice', 'goal': '...'}),
        InstanceConfig(prefab='basic_entity', role=Role.ENTITY,
                       params={'name': 'Bob', 'goal': '...'}),
        InstanceConfig(prefab='generic_gm', role=Role.GAME_MASTER,
                       params={'name': 'default rules'}),
    ],
    default_premise="Alice and Bob meet in a marketplace.",
    default_max_steps=20,
)

sim = Simulation(
    config=config,
    model=model,              # LanguageModel instance
    embedder=embedder_fn,     # Callable[[str], np.ndarray]
    engine=Sequential(),      # or Simultaneous()
)

log = sim.play(premise="...", max_steps=20)
# log is a SimulationLog with .to_html() and .to_json() methods
```

---

## 7. LLM Interface

### 7.1 LanguageModel ABC (concordia.language_model.language_model)

```python
class LanguageModel(ABC):
    def sample_text(
        prompt: str,
        *,
        max_tokens: int = 5000,
        terminators: Collection[str] = (),
        temperature: float = 1.0,
        top_p: float = 0.95,
        top_k: int = 64,
        timeout: float = 60,
        seed: int | None = None,
    ) -> str

    def sample_choice(
        prompt: str,
        responses: Sequence[str],
        *,
        seed: int | None = None,
    ) -> tuple[int, str, Mapping[str, Any]]
    # Returns (chosen_index, chosen_response, info_dict)
```

### 7.2 Available Implementations

| Class | Module | Notes |
|-------|--------|-------|
| `NoLanguageModel` | `concordia.language_model.no_language_model` | Returns "" / first choice (debug) |
| `RandomChoiceLanguageModel` | same | Random choice (testing) |
| `BiasedMedianChoiceLanguageModel` | same | Biased toward median (testing) |
| `GptLanguageModel` | `concordia.contrib.language_models.openai.gpt_model` | OpenAI API |
| `AzureGptLanguageModel` | `.../openai/azure_gpt_model` | Azure OpenAI |
| `GeminiLanguageModel` | `.../google/gemini_model` | Google Gemini |
| `OllamaLanguageModel` | `.../ollama/ollama_model` | Local Ollama |
| `GroqLanguageModel` | `.../groq/groq_model` | Groq API |
| `MistralLanguageModel` | `.../mistral/mistral_model` | Mistral API |
| `TogetherAiLanguageModel` | `.../together/together_ai_model` | Together AI |
| `VllmLanguageModel` | `.../vllm/vllm_model` | vLLM server |
| `HuggingFaceLanguageModel` | `.../huggingface/huggingface_model` | HuggingFace |

### 7.3 Wrappers

- `CallLimitWrapper` -- limits total API calls
- `RetryWrapper` -- retries on failure
- `ProfiledLanguageModel` -- measures latency/usage

### 7.4 Usage Example (OpenAI)

```python
from concordia.contrib.language_models.openai.gpt_model import GptLanguageModel

model = GptLanguageModel(
    model_name="gpt-4o-mini",
    api_key="sk-...",            # or set OPENAI_API_KEY env var
)

response = model.sample_text("What is 2+2?")
idx, choice, info = model.sample_choice("Pick a color:", ["red", "blue", "green"])
```

---

## 8. Creating Custom Components

### 8.1 Custom ContextComponent

```python
from concordia.typing import entity_component
from concordia.typing import entity as entity_lib

class StatusSignalComponent(entity_component.ContextComponent):
    """Component that tracks and displays a social status signal."""

    def __init__(self, initial_status: str = "unknown"):
        self._status = initial_status

    def pre_act(self, action_spec: entity_lib.ActionSpec) -> str:
        return f"Current social status: {self._status}"

    def post_act(self, action_attempt: str) -> str:
        # Could update status based on action taken
        return ""

    def pre_observe(self, observation: str) -> str:
        # Could extract status info from observations
        if "promoted" in observation:
            self._status = "high"
        return ""

    def update(self) -> None:
        pass

    def get_state(self) -> entity_component.ComponentState:
        return {"status": self._status}

    def set_state(self, state: entity_component.ComponentState) -> None:
        self._status = state.get("status", "unknown")
```

### 8.2 Custom ActingComponent

```python
class FixedStrategyAct(entity_component.ActingComponent):
    """Always chooses a fixed strategy (for baseline experiments)."""

    def __init__(self, strategy: str = "cooperate"):
        self._strategy = strategy

    def get_action_attempt(self, context, action_spec):
        if action_spec.output_type == entity_lib.OutputType.CHOICE:
            if self._strategy in action_spec.options:
                return self._strategy
            return action_spec.options[0]
        return f"{self.get_entity().name}: {self._strategy}"

    def get_state(self):
        return {"strategy": self._strategy}
    def set_state(self, state):
        self._strategy = state.get("strategy", self._strategy)
```

---

## 9. Signaling-Related Content

**No signaling-specific code exists in the gdm-concordia package.**

A grep for "signal" across the entire installed package returned zero results.

However, the framework provides the building blocks needed for a signaling simulation:

1. **PayoffMatrix component** -- Can encode signaling game payoffs (sender/receiver)
2. **SceneSpec / SceneTypeSpec** -- Can define multi-round signaling interactions with per-player action specs (e.g., sender chooses signal, receiver chooses action)
3. **`game_theoretic_and_dramaturgic.GameMaster`** -- Pre-built GM for matrix/strategic games
4. **Custom ContextComponents** -- Can implement status tracking, signal cost modeling, reputation systems
5. **AssociativeMemory** -- Agents remember and learn from past signaling outcomes
6. **ActionSpec(output_type=CHOICE, options=[...])** -- Restricts agents to valid signal/action sets

### Recommended Approach for Status-Signal Simulation

```
Entity A (sender):
  - StatusComponent: tracks true type (high/low quality)
  - CostComponent: tracks signaling cost
  - Memory: remembers past outcomes
  -> Chooses signal (CHOICE action)

Entity B (receiver):
  - BeliefComponent: tracks beliefs about sender types
  - Memory: remembers past signals and outcomes
  -> Chooses response (CHOICE action)

GameMaster:
  - PayoffMatrix: maps (signal, response) -> payoffs
  - SceneTracker: manages rounds
  - EventResolution: resolves outcomes
```

---

## 10. Available GM Prefabs

| Prefab | File | Use Case |
|--------|------|----------|
| `generic.GameMaster` | `prefabs/game_master/generic.py` | General purpose, LLM-driven |
| `game_theoretic_and_dramaturgic.GameMaster` | `prefabs/game_master/game_theoretic_and_dramaturgic.py` | Matrix games with PayoffMatrix + scenes |
| `dialogic.GameMaster` | `prefabs/game_master/dialogic.py` | Conversation-focused |
| `situated.GameMaster` | `prefabs/game_master/situated.py` | Physically situated agents |
| `scripted.GameMaster` | `prefabs/game_master/scripted.py` | Pre-scripted scenarios |
| `marketplace.GameMaster` | `prefabs/game_master/marketplace.py` | Market interactions |
| `psychology_experiment.GameMaster` | `prefabs/game_master/psychology_experiment.py` | Psychology experiments |
| `interviewer.GameMaster` | `prefabs/game_master/interviewer.py` | Interview format |
| `formative_memories_initializer.GameMaster` | `prefabs/game_master/formative_memories_initializer.py` | Initialize agent backstories |

---

## 11. Key Import Patterns

```python
# Core
from concordia.agents.entity_agent import EntityAgent
from concordia.agents.entity_agent_with_logging import EntityAgentWithLogging
from concordia.typing.entity import ActionSpec, OutputType, Entity
from concordia.typing.entity_component import ContextComponent, ActingComponent, Phase
from concordia.typing.scene import SceneSpec, SceneTypeSpec
from concordia.typing.prefab import Config, InstanceConfig, Role, Prefab

# Memory
from concordia.associative_memory.basic_associative_memory import AssociativeMemoryBank
from concordia.components.agent.memory import AssociativeMemory, DEFAULT_MEMORY_COMPONENT_KEY

# Components
from concordia.components.agent import (
    concat_act_component,
    constant,
    instructions,
    memory,
    observation,
    question_of_recent_memories,
    all_similar_memories,
)
from concordia.components.game_master import (
    event_resolution,
    instructions as gm_instructions,
    make_observation,
    next_acting,
    payoff_matrix,
    scene_tracker,
    switch_act,
    terminate,
)

# LLM
from concordia.language_model.language_model import LanguageModel
from concordia.language_model.no_language_model import NoLanguageModel
from concordia.contrib.language_models.openai.gpt_model import GptLanguageModel

# Simulation
from concordia.prefabs.simulation.generic import Simulation
from concordia.environment.engines.sequential import Sequential

# Prefabs
from concordia.prefabs.entity import basic, rational, puppet
from concordia.prefabs.game_master import generic, game_theoretic_and_dramaturgic
```
