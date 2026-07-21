"""Groq chat completions client."""

from __future__ import annotations

from groq import Groq

from src.models.base import ModelResponse


class GroqClient:
    name = "Groq"

    def __init__(self, api_key: str, model: str) -> None:
        self._client = Groq(api_key=api_key)
        self._model = model

    def answer(self, prompt: str) -> ModelResponse:
        response = self._client.chat.completions.create(
            model=self._model,
            messages=[{"role": "user", "content": prompt}],
        )
        content = response.choices[0].message.content or ""
        return ModelResponse(provider=self.name, model=self._model, content=content.strip())
