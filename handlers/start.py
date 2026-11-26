from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, Message

from config import Config
from keyboards.catalog_kb import shop_button
from keyboards.main_menu import CONTACT_TEXTS, DELIVERY_TEXTS, main_menu_kb

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext, config: Config) -> None:
    await state.clear()
    text = (
        "<b>by herline</b> 🤍\n\n"
        "<i>бренд для тех, кто не вне рамок</i>\n\n"
        "здесь вы можете:\n"
        "- изучить наши айтемы\n"
        "- выбрать размер\n"
        "- оформить заказ\n\n"
        "дальше я:"
    )
    await message.answer(text, reply_markup=main_menu_kb(config.webapp_url))


@router.message(Command("shop"))
async def cmd_shop(message: Message, config: Config) -> None:
    if not config.webapp_url:
        await message.answer("магазин скоро откроется 🤍", reply_markup=main_menu_kb())
        return
    await message.answer(
        "<b>by herline</b> 🤍",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[shop_button(config.webapp_url)]]),
    )


@router.message(F.text.in_(DELIVERY_TEXTS))
async def delivery_and_payment(message: Message, config: Config) -> None:
    text = (
        "<b>доставка и оплата</b>\n\n"
        "После оформления заказа мы связываемся с вами для подтверждения деталей.\n\n"
        "Оплата: по согласованию после подтверждения заказа.\n"
        "Доставка: обсуждается индивидуально в зависимости от страны и города.\n\n"
        "Если у вас есть вопросы по доставке, напишите нам через кнопку <b>хочу связаться с вами!</b>."
    )
    await message.answer(text, reply_markup=main_menu_kb(config.webapp_url))


@router.message(F.text.in_(CONTACT_TEXTS))
async def contact_info(message: Message, config: Config) -> None:
    text = (
        "<b>Связаться с нами</b>\n\n"
        "Если у вас есть вопросы по размеру, доставке или заказу, напишите мне:\n\n"
        "Telegram: @by_herline_shop\n"
        "Instagram: @by_herline"
    )
    await message.answer(text, reply_markup=main_menu_kb(config.webapp_url))
