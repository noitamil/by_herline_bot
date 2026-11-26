import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, MenuButtonDefault, MenuButtonWebApp, WebAppInfo

from config import load_config
from handlers.catalog import router as catalog_router
from handlers.order import router as order_router
from handlers.start import router as start_router
from web.server import start_web


async def setup_bot_ui(bot: Bot, webapp_url: str | None) -> None:
    await bot.set_my_commands([
        BotCommand(command="start", description="главное меню"),
        BotCommand(command="shop", description="открыть магазин"),
        BotCommand(command="catalog", description="каталог в чате"),
    ])
    # Кнопка слева от поля ввода — открывает мини-апп в один тап.
    if webapp_url:
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(text="магазин", web_app=WebAppInfo(url=webapp_url))
        )
    else:
        await bot.set_chat_menu_button(menu_button=MenuButtonDefault())


async def main() -> None:
    logging.basicConfig(level=logging.INFO)

    config = load_config()
    bot = Bot(token=config.bot_token, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher(config=config)

    dp.include_router(start_router)
    dp.include_router(catalog_router)
    dp.include_router(order_router)

    runner = await start_web(bot, config)
    try:
        await setup_bot_ui(bot, config.webapp_url)
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
