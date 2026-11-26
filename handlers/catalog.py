from html import escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, FSInputFile, Message

from brand import CATEGORIES
from config import Config
from data.products import get_product
from keyboards.catalog_kb import categories_kb, product_card_kb, products_by_category_kb
from keyboards.main_menu import CATALOG_TEXTS
from keyboards.order_kb import sizes_kb
from states import OrderFlow

router = Router()

CATALOG_TEXT = "<b>Каталог by herline</b>\n\nВыберите категорию:"


def product_caption(product: dict) -> str:
    return (
        f"<b>{escape(product['name'], quote=False)}</b>\n\n"
        f"<i>Цена: {product['price']} рублей</i>\n\n"
        f"{escape(product['description'], quote=False)}\n\n"
        f"Доступные размеры: {', '.join(product['sizes'])}"
    )


async def send_product_card(message: Message, product: dict, config: Config) -> None:
    await message.answer_photo(
        photo=FSInputFile(product["photo"]),
        caption=product_caption(product),
        reply_markup=product_card_kb(product, config.webapp_url),
    )


@router.message(F.text.in_(CATALOG_TEXTS))
@router.message(Command("catalog"))
async def open_catalog(message: Message, config: Config) -> None:
    await message.answer(CATALOG_TEXT, reply_markup=categories_kb(config.webapp_url))


@router.callback_query(F.data.startswith("cat_"))
async def open_category(callback: CallbackQuery) -> None:
    category = callback.data.removeprefix("cat_")
    text = f"<b>{CATEGORIES.get(category, 'Категория')}</b>\n\nВыберите товар:"
    kb = products_by_category_kb(category)
    # С карточки (фото) — удаляем её и присылаем список; с текста — просто редактируем.
    if callback.message.photo:
        await callback.message.delete()
        await callback.message.answer(text, reply_markup=kb)
    else:
        await callback.message.edit_text(text, reply_markup=kb)
    await callback.answer()


@router.callback_query(F.data == "back_to_categories")
async def back_to_categories(callback: CallbackQuery, config: Config) -> None:
    await callback.message.edit_text(CATALOG_TEXT, reply_markup=categories_kb(config.webapp_url))
    await callback.answer()


@router.callback_query(F.data.startswith("product_"))
async def show_product_card(callback: CallbackQuery, config: Config) -> None:
    product = get_product(callback.data.removeprefix("product_"))
    if not product:
        await callback.answer("Товар не найден", show_alert=True)
        return
    await callback.message.delete()
    await send_product_card(callback.message, product, config)
    await callback.answer()


@router.callback_query(F.data.startswith("buy_"))
async def buy_product(callback: CallbackQuery, state: FSMContext) -> None:
    product = get_product(callback.data.removeprefix("buy_"))
    if not product:
        await callback.answer("Товар не найден", show_alert=True)
        return

    await state.clear()
    await state.update_data(
        product_id=product["id"],
        product_name=product["name"],
        price=product["price"],
        sizes=product["sizes"],
    )
    await state.set_state(OrderFlow.choosing_size)

    await callback.message.delete()
    await callback.message.answer(
        f"<b>{escape(product['name'], quote=False)}</b>\n\nВыберите размер:",
        reply_markup=sizes_kb(product["sizes"]),
    )
    await callback.answer()
