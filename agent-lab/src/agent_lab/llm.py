from __future__ import annotations

import os
from typing import Any

import httpx


class OllamaError(RuntimeError):
    """Raised when Ollama is unreachable or returns an error."""


class OllamaClient:
    """Minimal chat client for Ollama's native /api/chat endpoint."""

    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        timeout: float = 120.0,
    ) -> None:
        self.base_url = (base_url or os.getenv("OLLAMA_BASE_URL") or "http://127.0.0.1:11434").rstrip("/")
        self.model = model or os.getenv("OLLAMA_MODEL") or "llama3.2"
        self.timeout = timeout

    def list_models(self) -> list[str]:
        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.get(f"{self.base_url}/api/tags")
                resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise OllamaError(
                f"Cannot reach Ollama at {self.base_url}. "
                "Install/start Ollama, then run: ollama pull <model>"
            ) from exc

        models = resp.json().get("models") or []
        return [m.get("name", "") for m in models if m.get("name")]

    def chat(
        self,
        messages: list[dict[str, str]],
        *,
        model: str | None = None,
        temperature: float = 0.4,
        stream: bool = False,
    ) -> str:
        payload: dict[str, Any] = {
            "model": model or self.model,
            "messages": messages,
            "stream": stream,
            "options": {"temperature": temperature},
        }
        try:
            with httpx.Client(timeout=self.timeout) as client:
                resp = client.post(f"{self.base_url}/api/chat", json=payload)
                resp.raise_for_status()
        except httpx.HTTPError as exc:
            raise OllamaError(
                f"Ollama chat failed ({self.base_url}, model={payload['model']}): {exc}"
            ) from exc

        data = resp.json()
        message = data.get("message") or {}
        content = message.get("content")
        if not content:
            raise OllamaError(f"Empty response from Ollama: {data!r}")
        return str(content).strip()
