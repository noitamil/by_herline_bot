"""Веб-сервер мини-аппа: отдаёт витрину, каталог и принимает заказы."""

import json
import logging
import time
from html import escape
from pathlib import Path

from aiogram import Bot
from aiogram.utils.web_app import safe_parse_webapp_init_data
from aiohttp import web

from brand import BRAND, CATEGORIES
from config import Config
from data.products import PRODUCTS, get_product

ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT / "webapp"
IMAGES_DIR = ROOT / "images"
ORDERS_FILE = ROOT / "data" / "orders.jsonl"

MAX_ITEMS = 30
MAX_QTY = 10

log = logging.getLogger(__name__)

BOT_KEY = web.AppKey("bot", Bot)
CONFIG_KEY = web.AppKey("config", Config)


def _public_product(p: dict) -> dict:
    return {
        "id": p["id"],
        "category": p["category"],
        "name": p["name"],
        "price": p["price"],
        "description": p["description"],
        "sizes": p["sizes"],
        "photo": "/" + p["photo"],
    }


async def index(request: web.Request) -> web.FileResponse:
    return web.FileResponse(STATIC_DIR / "index.html", headers={"Cache-Control": "no-cache"})


async def catalog(request: web.Request) -> web.Response:
    return web.json_response({
        "brand": {k: BRAND[k] for k in ("name", "tagline", "currency", "telegram", "instagram")},
        "categories": [{"id": k, "title": v} for k, v in CATEGORIES.items()],
        "products": [_public_product(p) for p in PRODUCTS],
    })


def _next_order_number() -> int:
    if not ORDERS_FILE.exists():
        return 1
    with ORDERS_FILE.open(encoding="utf-8") as f:
        return sum(1 for _ in f) + 1


def _clean(value, limit: int) -> str:
    return str(value or "").strip()[:limit]


async def create_order(request: web.Request) -> web.Response:
    bot = request.app[BOT_KEY]
    config = request.app[CONFIG_KEY]

    # Проверяем, что запрос пришёл из Telegram от реального пользователя.
    init_data = request.headers.get("X-Telegram-Init-Data", "")
    try:
        auth = safe_parse_webapp_init_data(config.bot_token, init_data)
    except ValueError:
        return web.json_response({"error": "Откройте магазин из Telegram"}, status=401)
    if not auth.user:
        return web.json_response({"error": "Не удалось определить пользователя"}, status=401)

    try:
        body = await request.json()
    except json.JSONDecodeError:
        return web.json_response({"error": "Некорректный запрос"}, status=400)

    # Цены и наличие размеров берём только с сервера — клиенту не доверяем.
    items, total = [], 0
    for raw in (body.get("items") or [])[:MAX_ITEMS]:
        product = get_product(str(raw.get("id")))
        size = str(raw.get("size"))
        try:
            qty = max(1, min(MAX_QTY, int(raw.get("qty", 1))))
        except (TypeError, ValueError):
            qty = 1
        if not product or size not in product["sizes"]:
            continue
        items.append({"id": product["id"], "name": product["name"], "size": size,
                      "qty": qty, "price": product["price"]})
        total += product["price"] * qty

    if not items:
        return web.json_response({"error": "Корзина пуста"}, status=400)

    c = body.get("customer") or {}
    customer = {
        "first_name": _clean(c.get("first_name"), 80),
        "last_name": _clean(c.get("last_name"), 80),
        "phone": _clean(c.get("phone"), 30),
        "contact": _clean(c.get("contact"), 80),
        "comment": _clean(c.get("comment"), 500),
    }
    if not customer["first_name"] or len(customer["phone"]) < 7:
        return web.json_response({"error": "Укажите имя и телефон"}, status=400)

    user = auth.user
    number = _next_order_number()
    order = {
        "number": number,
        "created_at": int(time.time()),
        "user_id": user.id,
        "username": user.username,
        "items": items,
        "total": total,
        "customer": customer,
    }
    ORDERS_FILE.parent.mkdir(exist_ok=True)
    with ORDERS_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(order, ensure_ascii=False) + "\n")

    lines = "\n".join(
        f"• <b>{escape(i['name'], quote=False)}</b> — {i['size']} × {i['qty']} · {i['price'] * i['qty']} рублей"
        for i in items
    )
    username = f"@{escape(user.username, quote=False)}" if user.username else "нет username"
    comment = f"\nКомментарий: <i>{escape(customer['comment'], quote=False)}</i>" if customer["comment"] else ""

    admin_text = (
        f"<b>Новый заказ №{number}</b> · из мини-аппа\n\n"
        f"{lines}\n\n"
        f"Итого: <b>{total} рублей</b>\n\n"
        f"Имя: {escape(customer['first_name'], quote=False)}\n"
        f"Фамилия: {escape(customer['last_name'], quote=False)}\n"
        f"Телефон: {escape(customer['phone'], quote=False)}\n"
        f"Контакт: {escape(customer['contact'], quote=False)}"
        f"{comment}\n\n"
        f"Telegram ID: <code>{user.id}</code>\n"
        f"Username: {username}"
    )
    user_text = (
        f"Спасибо 🤍 Ваш заказ №{number} принят! Мы свяжемся с вами в ближайшее время.\n\n"
        f"{lines}\n\n"
        f"Итого: <b>{total} рублей</b>"
    )

    try:
        await bot.send_message(config.admin_id, admin_text)
    except Exception:  # заказ уже сохранён — не теряем его из-за ошибки отправки
        log.exception("Не удалось отправить заказ админу")
    try:
        await bot.send_message(user.id, user_text)
    except Exception:
        log.exception("Не удалось отправить подтверждение покупателю")

    return web.json_response({"ok": True, "number": number, "total": total})


def create_app(bot: Bot, config: Config) -> web.Application:
    app = web.Application(client_max_size=64 * 1024)
    app[BOT_KEY] = bot
    app[CONFIG_KEY] = config
    app.router.add_get("/", index)
    app.router.add_get("/api/catalog", catalog)
    app.router.add_post("/api/order", create_order)
    app.router.add_static("/images/", IMAGES_DIR)
    app.router.add_static("/static/", STATIC_DIR)
    return app


async def start_web(bot: Bot, config: Config) -> web.AppRunner:
    runner = web.AppRunner(create_app(bot, config))
    await runner.setup()
    await web.TCPSite(runner, config.web_host, config.web_port).start()
    log.info("Мини-апп доступен на http://%s:%s", config.web_host, config.web_port)
    return runner
