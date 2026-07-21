"""Anthropic Claude client for answers and synthesis."""

from __future__ import annotations

import anthropic

from src.models.base import ModelResponse


class ClaudeClient:
    name = "Claude"

    def __init__(self, api_key: str, model: str) -> None:
        self._client = anthropic.Anthropic(api_key=api_key)
        self._model = model

    def answer(self, prompt: str) -> ModelResponse:
        message = self._client.messages.create(
            model=self._model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )
        content = self._extract_text(message)
        return ModelResponse(provider=self.name, model=self._model, content=content)

    def synthesize(self, system: str, user: str) -> str:
        message = self._client.messages.create(
            model=self._model,
            max_tokens=4096,
            system=system,
            messages=[{"role": "user", "content": user}],
        )
        return self._extract_text(message)

    @staticmethod
    def _extract_text(message: anthropic.types.Message) -> str:
        parts: list[str] = []
        for block in message.content:
            if getattr(block, "type", None) == "text":
                parts.append(block.text)
        return "\n".join(parts).strip()
