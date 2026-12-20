"""Step 4 of RAG: the LLM. Talks to any OpenAI-compatible /chat/completions API."""
import re

import requests

from app.config import LLM_API_KEY, LLM_BASE_URL, LLM_MODEL, LLM_REASONING_EFFORT
from app.services.errors import AppError


def is_configured() -> bool:
    return bool(LLM_API_KEY)


def chat(messages: list[dict], temperature: float = 0.2, max_tokens: int = 1024) -> str:
    if not is_configured():
        raise AppError("LLM_API_KEY is not set, so the AI model is unavailable.", 503)

    payload = {"model": LLM_MODEL, "messages": messages, "temperature": temperature, "max_tokens": max_tokens}
    if LLM_REASONING_EFFORT:
        payload["reasoning_effort"] = LLM_REASONING_EFFORT

    try:
        response = requests.post(
            f"{LLM_BASE_URL.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {LLM_API_KEY}"},
            json=payload,
            timeout=60,
        )
    except requests.RequestException as exc:
        raise AppError(f"Could not reach the LLM service: {exc}", 502)

    if response.status_code != 200:
        raise AppError(f"LLM service error {response.status_code}: {response.text[:200]}", 502)

    content = response.json()["choices"][0]["message"].get("content") or ""
    content = re.sub(r"<think>.*?</think>", "", content, flags=re.DOTALL)  # some models show their reasoning
    return content.strip()
