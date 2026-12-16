import os
import hmac
import hashlib
import json
import time
from urllib.parse import parse_qsl

from aiohttp import web
from config import BOT_TOKEN
from database import get_balance, register_user

routes = web.RouteTableDef()


def verify_telegram_init_data(init_data):
    if not BOT_TOKEN or not init_data:
        return None

    try:
        parsed = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = parsed.pop("hash", None)

        if not received_hash:
            return None

        data_check_string = "\n".join(
            f"{key}={value}"
            for key, value in sorted(parsed.items())
        )

        secret_key = hmac.new(
            b"WebAppData",
            BOT_TOKEN.encode(),
            hashlib.sha256
        ).digest()

        calculated_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(calculated_hash, received_hash):
            return None

        auth_date = int(parsed.get("auth_date", "0"))

        if time.time() - auth_date > 86400:
            return None

        user = json.loads(parsed.get("user", "{}"))

        if not user.get("id"):
            return None

        return user

    except (ValueError, TypeError, json.JSONDecodeError):
        return None


@routes.get("/api/health")
async def health(request):
    return web.json_response({
        "success": True,
        "service": "My Video AI",
        "backend": "online"
    })


@routes.get("/api/me")
async def get_me(request):
    init_data = request.headers.get("X-Telegram-Init-Data", "")
    user = verify_telegram_init_data(init_data)

    if not user:
        return web.json_response(
            {"success": False, "error": "Unauthorized"},
            status=401
        )

    return web.json_response({
        "success": True,
        "user": {
            "id": user["id"],
            "first_name": user.get("first_name", ""),
            "username": user.get("username", "")
        }
    })


@routes.get("/api/balance")
async def get_user_balance(request):
    init_data = request.headers.get("X-Telegram-Init-Data", "")
    user = verify_telegram_init_data(init_data)

    if not user:
        return web.json_response(
            {"success": False, "error": "Unauthorized"},
            status=401
        )

    user_id = int(user["id"])

    register_user(user_id, user.get("username", ""))

    balance = get_balance(user_id)

    return web.json_response({
        "success": True,
        "credits": balance
    })


app = web.Application(client_max_size=20 * 1024 * 1024)
app.add_routes(routes)


if __name__ == "__main__":
    web.run_app(app, host="127.0.0.1", port=8080)
