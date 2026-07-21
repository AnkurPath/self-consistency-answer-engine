"""Shared types for model providers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class ModelResponse:
    provider: str
    model: str
    content: str


class AnswerProvider(Protocol):
    name: str

    def answer(self, prompt: str) -> ModelResponse:
        """Return a model response for the given user prompt."""
        ...
