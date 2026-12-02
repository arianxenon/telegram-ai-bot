"""Telegram AI bot powered by OpenRouter."""

from __future__ import annotations

import logging
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

import config
import memory
from ai import AIError, ask

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

WELCOME = (
    "سلام! 👋 من یک دستیار هوش مصنوعی هستم.\n\n"
    "هر سؤالی داری بپرس — فارسی یا انگلیسی.\n\n"
    "دستورها:\n"
    "• /reset — پاک کردن حافظه‌ی گفتگو\n"
    "• /model — نمایش مدل فعلی\n"
    "• /help — راهنما"
)


class _HealthHandler(BaseHTTPRequestHandler):
    """Tiny HTTP endpoint so hosting platforms see an open port."""

    def do_GET(self) -> None:  # noqa: N802
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(b"ok")

    def log_message(self, *args) -> None:  # silence request logs
        return


def start_health_server(port: int) -> None:
    server = ThreadingHTTPServer(("0.0.0.0", port), _HealthHandler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    logger.info("Health server listening on port %s", port)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(WELCOME)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "🤖 <b>راهنما</b>\n\n"
        "فقط پیام بفرست تا جواب بگیری.\n"
        "/reset — شروع گفتگوی تازه\n"
        "/model — مدل فعلی\n\n"
        f"مدل: <code>{config.OPENROUTER_MODEL}</code>",
        parse_mode="HTML",
    )


async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    memory.reset(update.effective_chat.id)
    await update.message.reply_text("حافظه‌ی گفتگو پاک شد. از نو شروع کنیم! ✨")


async def show_model(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(f"مدل فعلی: {config.OPENROUTER_MODEL}")


def split_message(text: str, size: int = 4000) -> list[str]:
    """Telegram allows 4096 chars per message."""
    return [text[i : i + size] for i in range(0, len(text), size)] or [""]


async def on_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    text = (update.message.text or "").strip()
    if not text:
        return

    memory.add(chat_id, "user", text)
    await update.effective_chat.send_action(ChatAction.TYPING)

    try:
        reply = await ask(memory.get(chat_id))
    except AIError as exc:
        # Drop the unanswered user message so history stays consistent.
        memory.reset(chat_id)
        await update.message.reply_text(f"⚠️ {exc}")
        return

    memory.add(chat_id, "assistant", reply)
    for chunk in split_message(reply):
        await update.message.reply_text(chunk)


def main() -> None:
    config.validate()
    builder = (
        Application.builder()
        .token(config.TELEGRAM_BOT_TOKEN)
        .connect_timeout(30.0)
        .read_timeout(30.0)
        .write_timeout(30.0)
        .pool_timeout(30.0)
    )
    if config.PROXY_URL:
        builder = builder.proxy(config.PROXY_URL).get_updates_proxy(config.PROXY_URL)
        logger.info("Using proxy %s", config.PROXY_URL)
    app = builder.build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(CommandHandler("model", show_model))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_message))

    if config.PORT:
        start_health_server(config.PORT)

    logger.info("Bot is running with model %s", config.OPENROUTER_MODEL)
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
