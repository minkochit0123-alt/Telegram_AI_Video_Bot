import os
import re
import logging

from aiohttp import web
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
)
from telegram.request import HTTPXRequest

from config import BOT_TOKEN
from database import init_db
from billing import init_billing

from bot import (
    start,
    myid_command,
    balance_command,
    addcredits_command,
    refund_command,
    history_command,
    jobs_command,
    stats_command,
    users_command,
    checkuser_command,
    button_handler,
    movie_video_handler,
    photo_handler,
    text_prompt_handler,
)

from web_backend import routes as backend_routes


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)
logger = logging.getLogger(__name__)


def build_bot():
    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is missing!")

    telegram_request = HTTPXRequest(
        connection_pool_size=10,
        connect_timeout=60,
        read_timeout=60,
        write_timeout=60,
        pool_timeout=60,
        httpx_kwargs={"trust_env": False},
    )

    bot_app = (
        Application.builder()
        .token(BOT_TOKEN)
        .request(telegram_request)
        .build()
    )

    bot_app.add_handler(CommandHandler("start", start))
    bot_app.add_handler(CommandHandler("myid", myid_command))
    bot_app.add_handler(CommandHandler("balance", balance_command))
    bot_app.add_handler(CommandHandler("addcredits", addcredits_command))
    bot_app.add_handler(CommandHandler("refund", refund_command))
    bot_app.add_handler(CommandHandler("history", history_command))
    bot_app.add_handler(CommandHandler("jobs", jobs_command))
    bot_app.add_handler(CommandHandler("stats", stats_command))
    bot_app.add_handler(CommandHandler("users", users_command))
    bot_app.add_handler(CommandHandler("checkuser", checkuser_command))
    bot_app.add_handler(CallbackQueryHandler(button_handler))
    bot_app.add_handler(MessageHandler(filters.VIDEO, movie_video_handler))
    bot_app.add_handler(MessageHandler(filters.PHOTO, photo_handler))
    bot_app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, text_prompt_handler)
    )

    return bot_app


async def telegram_webhook(request):
    secret = os.getenv("WEBHOOK_SECRET", "")

    if not secret:
        return web.json_response(
            {"success": False, "error": "Webhook is not configured"},
            status=503,
        )

    received_secret = request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token", ""
    )

    if not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", secret):
        return web.json_response(
            {"success": False, "error": "Invalid server configuration"},
            status=500,
        )

    if received_secret != secret:
        return web.json_response(
            {"success": False, "error": "Unauthorized"},
            status=403,
        )

    try:
        data = await request.json()
        bot_app = request.app["telegram_app"]
        update = Update.de_json(data, bot_app.bot)
        await bot_app.process_update(update)

        return web.json_response({"success": True})

    except Exception:
        logger.exception("Webhook update processing failed")
        return web.json_response(
            {"success": False, "error": "Update processing failed"},
            status=400,
        )


async def on_startup(app):
    init_db()
    init_billing()

    bot_app = app["telegram_app"]
    await bot_app.initialize()
    await bot_app.start()

    webhook_url = os.getenv("WEBHOOK_URL", "").rstrip("/")
    webhook_secret = os.getenv("WEBHOOK_SECRET", "")

    if webhook_url:
        if not webhook_url.startswith("https://"):
            raise ValueError("WEBHOOK_URL must use HTTPS")

        if not re.fullmatch(r"[A-Za-z0-9_-]{1,256}", webhook_secret):
            raise ValueError("WEBHOOK_SECRET is missing or invalid")

        await bot_app.bot.set_webhook(
            url=f"{webhook_url}/telegram-webhook",
            secret_token=webhook_secret,
            allowed_updates=Update.ALL_TYPES,
        )
        logger.info("Telegram webhook configured")
    else:
        logger.warning("WEBHOOK_URL is not set; webhook is not configured")


async def on_cleanup(app):
    bot_app = app["telegram_app"]

    if bot_app.running:
        await bot_app.stop()

    await bot_app.shutdown()


def create_server():
    bot_app = build_bot()

    app = web.Application(client_max_size=20 * 1024 * 1024)
    app["telegram_app"] = bot_app

    app.add_routes(backend_routes)
    app.router.add_post("/telegram-webhook", telegram_webhook)

    app.on_startup.append(on_startup)
    app.on_cleanup.append(on_cleanup)

    return app


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8080"))
    web.run_app(create_server(), host="0.0.0.0", port=port)
