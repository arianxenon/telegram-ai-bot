"""Configuration loaded from environment variables."""

from __future__ import annotations

import os

from dotenv import load_dotenv

load_dotenv()


def _int(name: str, default: int) -> int:
    try:
        return int(os.getenv(name, str(default)))
    except ValueError:
        return default


# --- Telegram ---
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()

# --- OpenRouter ---
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "nvidia/nemotron-3-ultra-550b-a55b:free")
MAX_TOKENS = _int("MAX_TOKENS", 1024)

# How many past messages to remember per chat (user + assistant).
MAX_HISTORY = _int("MAX_HISTORY", 20)

# Optional proxy for reaching Telegram/OpenRouter (e.g. in Iran).
# Examples: socks5://127.0.0.1:10808  or  http://127.0.0.1:7890
PROXY_URL = os.getenv("PROXY_URL", "").strip() or None

SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "تو یک دستیار هوشمند، دقیق و دوستانه هستی. "
    "به زبان همان کاربر پاسخ بده (فارسی یا انگلیسی). "
    "پاسخ‌ها را کوتاه، مفید و واضح بده.",
).strip()

# --- Hosting ---
# On Render/Koyeb/Fly this is set automatically or by you.
# If PORT is set, the bot also starts a tiny HTTP health server so the host
# keeps it alive. Locally it stays empty and only polling runs.
PORT = _int("PORT", 0)


def validate() -> None:
    missing = []
    if not TELEGRAM_BOT_TOKEN:
        missing.append("TELEGRAM_BOT_TOKEN")
    if not OPENROUTER_API_KEY:
        missing.append("OPENROUTER_API_KEY")
    if missing:
        raise SystemExit(
            "Missing required environment variables: "
            + ", ".join(missing)
            + "\nCopy .env.example to .env and fill them in."
        )
