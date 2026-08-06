# Self-Consistency Answer Engine

**Multi-model LLM orchestration that improves answer quality by cross-checking OpenAI, Claude, and Groq — then synthesizing the best result.**

A production-minded Python CLI that fans out one prompt to three providers in parallel, compares their outputs, and uses Claude as a judge to produce a single refined answer. Built to demonstrate multi-provider API design, concurrent I/O, and practical LLM orchestration patterns.

---

## Why this exists

Single-model answers can be confident and wrong. This project applies a **self-consistency** pattern: query multiple frontier models independently, surface disagreements, and synthesize a stronger final response — instead of trusting any one model blindly.

| Without this | With this |
|---|---|
| One model, one blind spot | Three independent perspectives |
| No visibility into disagreement | Explicit comparison before the final answer |
| Sequential API calls | Parallel fan-out via `ThreadPoolExecutor` |

---

## How it works

```
┌─────────────┐
│  User prompt │
└──────┬──────┘
       │
       ▼
┌──────────────────────────────────────────┐
│         Parallel collection              │
│  ┌────────┐  ┌────────┐  ┌────────┐     │
│  │ OpenAI │  │ Claude │  │  Groq  │     │
│  └────┬───┘  └────┬───┘  └────┬───┘     │
└───────┼───────────┼───────────┼──────────┘
        └───────────┼───────────┘
                    ▼
         ┌─────────────────────┐
         │  Claude synthesizer │
         │  compare → refine   │
         └──────────┬──────────┘
                    ▼
         ┌─────────────────────┐
         │ Synthesized answer  │
         │ + short comparison  │
         └─────────────────────┘
```

1. **Collect** — OpenAI, Claude, and Groq are queried concurrently with the same (context-aware) prompt.
2. **Compare** — Claude evaluates strengths, weaknesses, and material disagreements across responses.
3. **Synthesize** — A refined final answer merges the strongest ideas — not a paraphrase of any single model.

Conversational mode keeps the last 6 turns of history so follow-ups stay coherent across sessions.

---

## Features

- **Parallel multi-provider orchestration** — OpenAI, Anthropic Claude, and Groq in one turn
- **Claude-as-judge synthesis** — structured comparison + refined final answer
- **Conversational CLI** — persistent short-term memory across turns
- **Resilient fan-out** — per-provider errors are isolated; synthesis continues with successful responses
- **Rich terminal UX** — markdown panels, spinners, and clear provider labeling
- **Configurable models** — override defaults via environment variables
- **Clean architecture** — protocol-based providers, frozen settings, typed orchestration results

---

## Tech stack

| Layer | Choice |
|---|---|
| Language | Python 3.13+ |
| CLI | Typer |
| Terminal UI | Rich |
| Concurrency | `concurrent.futures.ThreadPoolExecutor` |
| Providers | OpenAI SDK · Anthropic SDK · Groq SDK |
| Config | `python-dotenv` + frozen dataclasses |
| Packaging | `uv` · Hatchling |

**Keywords recruiters care about:** LLM orchestration · multi-agent / multi-model pipelines · API integration · concurrent programming · CLI product design · typed Python · prompt engineering

---

## Quick start

### 1. Clone & install

```bash
git clone https://github.com/AnkurPath/self-consistency-answer-engine.git
cd self-consistency-answer-engine
uv sync
```

### 2. Configure API keys

Create a `.env` in the project root:

```env
OPENAI_API_KEY=sk-...
CLAUDE_API_KEY=sk-ant-...
GROQ_API_KEY=gsk_...
```

Optional model overrides (defaults shown):

```env
OPENAI_MODEL=gpt-4o-mini
CLAUDE_MODEL=claude-sonnet-4-5
GROQ_MODEL=llama-3.3-70b-versatile
```

### 3. Run

```bash
# Conversational mode (type exit / quit to leave)
uv run main.py chat

# Or via the installed entrypoint
uv run ask chat
```

Each turn prints every provider’s answer, then a green **Synthesized Final Answer** panel.

---

## Project structure

```
self-consistency-answer-engine/
├── main.py                 # Entrypoint
├── pyproject.toml          # Project metadata & dependencies
├── src/
│   ├── cli.py              # Typer app, chat loop, Rich rendering
│   ├── config.py           # Env validation & Settings dataclass
│   ├── orchestrator.py     # Parallel collect + Claude synthesize
│   └── models/
│       ├── base.py         # ModelResponse + AnswerProvider protocol
│       ├── openai_client.py
│       ├── claude_client.py  # Answers + synthesis
│       └── groq_client.py
└── README.md
```

Design notes:

- **`AnswerProvider` protocol** — providers are swappable without changing the orchestrator
- **Separation of concerns** — I/O clients, orchestration, and CLI presentation stay independent
- **Fail-soft collection** — one provider outage does not crash the whole turn

---

## Example session

```text
You: What are the trade-offs of using Redis vs Postgres for session storage?

┌─ OpenAI ─────────────────────────────────────────┐
│ … provider-specific analysis …                   │
└──────────────────────────────────────────────────┘
┌─ Claude ─────────────────────────────────────────┐
│ … provider-specific analysis …                   │
└──────────────────────────────────────────────────┘
┌─ Groq ───────────────────────────────────────────┐
│ … provider-specific analysis …                   │
└──────────────────────────────────────────────────┘

┌─ Synthesized Final Answer ───────────────────────┐
│ ## Comparison                                    │
│ … where models agree / diverge …                 │
│ ## Final Answer                                  │
│ … refined, merged recommendation …               │
└──────────────────────────────────────────────────┘
```

---

## What this project demonstrates

If you are reviewing this as a portfolio piece, it highlights:

1. **Systems thinking with LLMs** — treating models as unreliable workers that need aggregation, not oracles
2. **Concurrent API design** — parallel I/O with isolated error handling
3. **Extensible architecture** — protocol-driven providers ready for new backends
4. **Product polish** — conversational UX, markdown rendering, graceful degradation
5. **Practical engineering hygiene** — env validation, typed configs, clear module boundaries

---

## Requirements

- Python ≥ 3.13
- [uv](https://docs.astral.sh/uv/)
- Valid API keys for OpenAI, Anthropic, and Groq

---

## License

Personal / portfolio project. Feel free to fork and adapt.
