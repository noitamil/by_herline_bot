import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    bot_token: str
    admin_id: int
    # Публичный HTTPS-адрес мини-аппа (например, туннель cloudflared/ngrok или домен на сервере).
    # Если не задан, бот работает без кнопки магазина — только каталог в чате.
    webapp_url: str | None
    web_host: str
    web_port: int


def load_config() -> Config:
    bot_token = os.getenv("BOT_TOKEN")
    admin_id = os.getenv("ADMIN_ID")

    if not bot_token:
        raise RuntimeError("BOT_TOKEN is not set")
    if not admin_id:
        raise RuntimeError("ADMIN_ID is not set")

    webapp_url = (os.getenv("WEBAPP_URL") or "").strip().rstrip("/") or None

    return Config(
        bot_token=bot_token,
        admin_id=int(admin_id),
        webapp_url=webapp_url,
        web_host=os.getenv("WEB_HOST", "0.0.0.0"),
        web_port=int(os.getenv("WEB_PORT", "8080")),
    )
