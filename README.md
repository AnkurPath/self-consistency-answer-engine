# Self-Consistency Answer Engine

Typer CLI that sends one prompt to OpenAI, Claude, and Groq in parallel, then uses Claude to synthesize a refined final answer from all responses.

## Run After Pulling from GitHub

1. Clone the repository and enter the project directory:

```bash
git clone <your-repo-url>
cd self-consistency-answer-engine
```

2. Install dependencies:

```bash
uv sync
```

3. Create a `.env` file with your API keys:

```env
OPENAI_API_KEY=...
CLAUDE_API_KEY=...
GROQ_API_KEY=...
```

Optional model overrides: `OPENAI_MODEL`, `CLAUDE_MODEL`, `GROQ_MODEL` (default: `llama-3.3-70b-versatile`).

4. Run the CLI:

```bash
# Conversational (keep asking until exit/quit)
uv run main.py chat

# Or use the installed script entrypoint
uv run ask chat
```

The CLI keeps recent chat context across turns, prints each model’s answer, then a synthesized final answer.
