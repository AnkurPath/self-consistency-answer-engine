"""Load and validate application configuration from environment variables."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

_ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


@dataclass(frozen=True)
class Settings:
    openai_api_key: str
    claude_api_key: str
    groq_api_key: str
    openai_model: str
    claude_model: str
    groq_model: str


def load_settings() -> Settings:
    load_dotenv(_ENV_PATH)

    missing = [
        name
        for name in ("OPENAI_API_KEY", "CLAUDE_API_KEY", "GROQ_API_KEY")
        if not os.getenv(name)
    ]
    if missing:
        joined = ", ".join(missing)
        raise ValueError(
            f"Missing required environment variable(s): {joined}. "
            "Set them in .env or your shell environment."
        )

    return Settings(
        openai_api_key=os.environ["OPENAI_API_KEY"],
        claude_api_key=os.environ["CLAUDE_API_KEY"],
        groq_api_key=os.environ["GROQ_API_KEY"],
        openai_model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        claude_model=os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5"),
        groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
    )
