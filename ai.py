"""OpenRouter chat completion client."""

from __future__ import annotations

import httpx

import config

API_URL = "https://openrouter.ai/api/v1/chat/completions"


class AIError(Exception):
    """Raised when OpenRouter returns an error."""


async def ask(messages: list[dict]) -> str:
    """Send the conversation to OpenRouter and return the assistant reply."""
    payload = {
        "model": config.OPENROUTER_MODEL,
        "messages": [{"role": "system", "content": config.SYSTEM_PROMPT}, *messages],
        "max_tokens": config.MAX_TOKENS,
    }
    headers = {
        "Authorization": f"Bearer {config.OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        # Optional, recommended by OpenRouter for analytics/ranking.
        "HTTP-Referer": "https://github.com/",
        "X-Title": "Telegram AI Bot",
    }

    try:
        async with httpx.AsyncClient(timeout=90.0, proxy=config.PROXY_URL) as client:
            response = await client.post(API_URL, json=payload, headers=headers)
    except httpx.HTTPError as exc:
        raise AIError("اتصال به OpenRouter برقرار نشد. اینترنت/هاست را بررسی کن.") from exc

    if response.status_code == 401:
        raise AIError("کلید OpenRouter نامعتبر است (401). مقدار OPENROUTER_API_KEY را بررسی کن.")
    if response.status_code == 402:
        raise AIError("اعتبار حساب OpenRouter کافی نیست (402). یک مدل رایگان انتخاب کن.")
    if response.status_code == 429:
        raise AIError("درخواست‌ها زیاد شده (429). کمی صبر کن و دوباره بفرست.")
    if response.status_code == 404:
        raise AIError(
            "مدل پیدا نشد (404). مقدار OPENROUTER_MODEL را بررسی کن. "
            "مدل‌های رایگان: https://openrouter.ai/models?max_price=0"
        )
    if response.status_code != 200:
        raise AIError(f"خطای OpenRouter ({response.status_code}): {response.text[:200]}")

    data = response.json()
    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError) as exc:
        raise AIError("پاسخ OpenRouter قابل خواندن نبود.") from exc

    return (content or "").strip() or "پاسخی دریافت نشد."
