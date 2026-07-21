"""Orchestrate parallel model calls and Claude synthesis."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, field

from src.config import Settings
from src.models.base import AnswerProvider, ModelResponse
from src.models.claude_client import ClaudeClient
from src.models.groq_client import GroqClient
from src.models.openai_client import OpenAIClient

SYNTHESIS_SYSTEM = """\
You are an expert evaluator synthesizing multiple AI model answers into one refined response.

Given a user question and answers from different models:
1. Compare the answers: note strengths, weaknesses, and disagreements.
2. Identify the strongest ideas, facts, and explanations across all answers.
3. Produce a single refined final answer that merges the best parts.
4. Do NOT simply copy or lightly paraphrase any one model's response.
5. Briefly note material disagreements only when they matter to the answer.

Structure your output as:
## Comparison
(short comparison)

## Final Answer
(the refined synthesized answer — this is what the user primarily needs)
"""


@dataclass
class OrchestrationResult:
    prompt: str
    context_prompt: str
    responses: list[ModelResponse] = field(default_factory=list)
    errors: dict[str, str] = field(default_factory=dict)
    final_answer: str | None = None
    synthesis_error: str | None = None


def _call_provider(provider: AnswerProvider, prompt: str) -> ModelResponse:
    return provider.answer(prompt)


def collect_answers(
    prompt: str,
    settings: Settings,
    context_prompt: str | None = None,
) -> OrchestrationResult:
    """Fan out the prompt to all providers in parallel."""
    prompt_for_models = context_prompt or prompt
    providers: list[AnswerProvider] = [
        OpenAIClient(settings.openai_api_key, settings.openai_model),
        ClaudeClient(settings.claude_api_key, settings.claude_model),
        GroqClient(settings.groq_api_key, settings.groq_model),
    ]
    result = OrchestrationResult(prompt=prompt, context_prompt=prompt_for_models)

    with ThreadPoolExecutor(max_workers=len(providers)) as executor:
        futures = {
            executor.submit(_call_provider, provider, prompt_for_models): provider.name
            for provider in providers
        }
        for future in as_completed(futures):
            name = futures[future]
            try:
                result.responses.append(future.result())
            except Exception as exc:  # noqa: BLE001 — surface provider errors to the CLI
                result.errors[name] = str(exc)

    order = {"OpenAI": 0, "Claude": 1, "Groq": 2}
    result.responses.sort(key=lambda r: order.get(r.provider, 99))
    return result


def synthesize_answer(
    result: OrchestrationResult,
    settings: Settings,
) -> OrchestrationResult:
    """Use Claude to synthesize a refined final answer from collected responses."""
    if not result.responses:
        result.synthesis_error = "All model providers failed; cannot synthesize an answer."
        return result

    claude_client = ClaudeClient(settings.claude_api_key, settings.claude_model)
    user_payload = _build_synthesis_user_message(result.context_prompt, result.responses)
    try:
        result.final_answer = claude_client.synthesize(SYNTHESIS_SYSTEM, user_payload)
    except Exception as exc:  # noqa: BLE001
        result.synthesis_error = str(exc)

    return result


def run(
    prompt: str,
    settings: Settings,
    context_prompt: str | None = None,
) -> OrchestrationResult:
    """Collect answers from all models, then synthesize with Claude."""
    result = collect_answers(prompt, settings, context_prompt=context_prompt)
    return synthesize_answer(result, settings)


def _build_synthesis_user_message(prompt: str, responses: list[ModelResponse]) -> str:
    sections = [f"## User question\n{prompt}\n"]
    for response in responses:
        sections.append(
            f"## {response.provider} ({response.model})\n{response.content}\n"
        )
    sections.append(
        "Synthesize a refined final answer using the instructions in your system prompt."
    )
    return "\n".join(sections)
