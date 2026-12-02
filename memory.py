"""Very small in-memory conversation memory, one history per chat."""

from __future__ import annotations

from collections import defaultdict

import config

_histories: dict[int, list[dict]] = defaultdict(list)


def get(chat_id: int) -> list[dict]:
    return list(_histories[chat_id])


def add(chat_id: int, role: str, content: str) -> None:
    history = _histories[chat_id]
    history.append({"role": role, "content": content})
    # Keep only the most recent messages.
    if len(history) > config.MAX_HISTORY:
        del history[: -config.MAX_HISTORY]


def reset(chat_id: int) -> None:
    _histories.pop(chat_id, None)
