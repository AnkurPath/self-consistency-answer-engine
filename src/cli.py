"""Typer CLI for the self-consistency answer engine."""

from __future__ import annotations

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.status import Status

from src.config import Settings, load_settings
from src.orchestrator import OrchestrationResult, collect_answers, synthesize_answer

app = typer.Typer(
    name="self-consistency-answer-engine",
    help="Query multiple LLMs and synthesize a refined final answer.",
    add_completion=False,
    no_args_is_help=True,
)
console = Console()
err_console = Console(stderr=True)

_QUIT_WORDS = frozenset({"exit", "quit", "q"})
_MAX_MEMORY_TURNS = 6


@app.callback()
def _root() -> None:
    """Self-consistency answer engine."""

@app.command()
def chat() -> None:
    """Conversational mode: keep asking questions until you type exit/quit."""
    settings = _load_settings_or_exit()
    history: list[tuple[str, str]] = []
    console.print(
        "[bold]Conversational mode[/bold] — type a question, or "
        "[cyan]exit[/cyan]/[cyan]quit[/cyan] to leave.\n"
    )

    while True:
        try:
            prompt = typer.prompt("You").strip()
        except typer.Abort:
            console.print("\nGoodbye.")
            raise typer.Exit(code=0) from None

        if not prompt:
            continue
        if prompt.lower() in _QUIT_WORDS:
            console.print("Goodbye.")
            raise typer.Exit(code=0)

        final_answer = _run_once(prompt, settings, history)
        if final_answer:
            history.append((prompt, final_answer))
        console.print()


def _load_settings_or_exit() -> Settings:
    try:
        return load_settings()
    except ValueError as exc:
        err_console.print(f"[red]Configuration error:[/red] {exc}")
        raise typer.Exit(code=1) from exc


def _run_once(
    prompt: str,
    settings: Settings,
    history: list[tuple[str, str]],
) -> str | None:
    """Run one collect + synthesize cycle. Returns final answer on success."""
    contextual_prompt = _build_contextual_prompt(prompt, history)
    with Status(
        "[bold cyan]Querying OpenAI, Claude, Groq…[/bold cyan]",
        console=console,
        spinner="dots",
    ):
        result = collect_answers(
            prompt,
            settings,
            context_prompt=contextual_prompt,
        )

    _print_question_and_responses(result)

    if result.errors:
        for name, message in result.errors.items():
            err_console.print(f"[red]{name} failed:[/red] {message}")

    if not result.responses:
        err_console.print(
            "[red]Error:[/red] All model providers failed; cannot synthesize an answer."
        )
        return None

    with Status(
        "[bold cyan]Synthesizing final answer with Claude…[/bold cyan]",
        console=console,
        spinner="dots",
    ):
        result = synthesize_answer(result, settings)

    if result.synthesis_error:
        err_console.print(f"[red]Synthesis failed:[/red] {result.synthesis_error}")
        return None

    if not result.final_answer:
        err_console.print("[red]Error:[/red] No final answer was produced.")
        return None

    console.print()
    console.print(
        Panel(
            Markdown(result.final_answer),
            title="[bold green]Synthesized Final Answer[/bold green]",
            border_style="green",
            expand=True,
        )
    )
    return result.final_answer


def _build_contextual_prompt(
    prompt: str,
    history: list[tuple[str, str]],
) -> str:
    if not history:
        return prompt

    recent_history = history[-_MAX_MEMORY_TURNS:]
    lines = [
        "Use the conversation history to answer the latest user message.",
        "Prioritize the latest user message when there is any conflict.",
        "",
        "## Conversation History",
    ]
    for user_message, assistant_message in recent_history:
        lines.append(f"User: {user_message}")
        lines.append(f"Assistant: {assistant_message}")
        lines.append("")

    lines.append("## Latest User Message")
    lines.append(prompt)
    return "\n".join(lines)


def _print_question_and_responses(result: OrchestrationResult) -> None:
    console.print()
    console.print(
        Panel(
            result.prompt,
            title="[bold]Your Question[/bold]",
            border_style="blue",
            expand=True,
        )
    )

    styles = {
        "OpenAI": "cyan",
        "Claude": "magenta",
        "Groq": "yellow",
    }
    for response in result.responses:
        style = styles.get(response.provider, "white")
        console.print()
        console.print(
            Panel(
                Markdown(response.content),
                title=f"[bold {style}]{response.provider}[/bold {style}] ({response.model})",
                border_style=style,
                expand=True,
            )
        )


def main() -> None:
    app()
