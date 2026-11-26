from html import escape

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from config import Config
from data.products import get_product
from handlers.catalog import send_product_card
from keyboards.main_menu import main_menu_kb
from keyboards.order_kb import CANCEL_TEXTS, cancel_reply_kb, confirm_order_kb, phone_reply_kb
from states import OrderFlow

router = Router()


def order_details(data: dict) -> str:
    return (
        f"Товар: <b>{escape(data['product_name'], quote=False)}</b>\n"
        f"Размер: <b>{data['size']}</b>\n"
        f"Цена: <b>{data['price']} рублей</b>\n\n"
        f"Имя: {escape(data['first_name'], quote=False)}\n"
        f"Фамилия: {escape(data['last_name'], quote=False)}\n"
        f"Телефон: {escape(data['phone'], quote=False)}\n"
        f"Контакт: {escape(data['contact'], quote=False)}"
    )


@router.callback_query(OrderFlow.choosing_size, F.data.startswith("size_"))
async def choose_size(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    size = callback.data.removeprefix("size_")
    if size not in data.get("sizes", []):
        await callback.answer()
        return

    await state.update_data(size=size)
    await state.set_state(OrderFlow.entering_first_name)

    await callback.message.edit_text(
        f"<b>{escape(data['product_name'], quote=False)}</b>\n\nРазмер: <b>{size}</b> ✓", reply_markup=None
    )
    await callback.message.answer("Введите ваше <b>имя</b>:", reply_markup=cancel_reply_kb())
    await callback.answer()


@router.callback_query(OrderFlow.choosing_size, F.data == "back_to_product")
async def back_to_product(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    data = await state.get_data()
    await state.clear()
    product = get_product(data.get("product_id", ""))
    if not product:
        await callback.answer("Товар не найден", show_alert=True)
        return
    await callback.message.delete()
    await send_product_card(callback.message, product, config)
    await callback.answer()


@router.message(F.text.in_(CANCEL_TEXTS))
async def cancel_order_by_text(message: Message, state: FSMContext, config: Config) -> None:
    if await state.get_state() is None:
        return
    await state.clear()
    await message.answer(
        "Заказ отменён.\n\nВы можете начать заново:",
        reply_markup=main_menu_kb(config.webapp_url),
    )


@router.message(OrderFlow.entering_first_name, F.text)
async def get_first_name(message: Message, state: FSMContext) -> None:
    await state.update_data(first_name=message.text.strip()[:80])
    await state.set_state(OrderFlow.entering_last_name)
    await message.answer("Введите вашу <b>фамилию</b>:")


@router.message(OrderFlow.entering_last_name, F.text)
async def get_last_name(message: Message, state: FSMContext) -> None:
    await state.update_data(last_name=message.text.strip()[:80])
    await state.set_state(OrderFlow.entering_phone)
    await message.answer("Введите ваш <b>номер телефона</b>:", reply_markup=phone_reply_kb())


@router.message(OrderFlow.entering_phone, F.contact | F.text)
async def get_phone(message: Message, state: FSMContext) -> None:
    phone = message.contact.phone_number if message.contact else message.text.strip()
    if len(phone) < 7:
        await message.answer("Номер выглядит слишком коротким. Введите телефон ещё раз.")
        return

    await state.update_data(phone=phone[:30])
    await state.set_state(OrderFlow.entering_contact)
    await message.answer(
        "Введите <b>email</b> или <b>@username</b> в Telegram для связи:",
        reply_markup=cancel_reply_kb(),
    )


@router.message(OrderFlow.entering_contact, F.text)
async def get_contact(message: Message, state: FSMContext) -> None:
    await state.update_data(contact=message.text.strip()[:80])
    await state.set_state(OrderFlow.confirming_order)
    data = await state.get_data()

    await message.answer(
        f"<b>Проверьте ваш заказ:</b>\n\n{order_details(data)}",
        reply_markup=ReplyKeyboardRemove(),
    )
    await message.answer("Подтвердите заказ:", reply_markup=confirm_order_kb())


@router.callback_query(OrderFlow.confirming_order, F.data == "confirm_order")
async def confirm_order(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    data = await state.get_data()
    await state.clear()

    user = callback.from_user
    username = f"@{escape(user.username, quote=False)}" if user.username else "нет username"

    await callback.bot.send_message(
        chat_id=config.admin_id,
        text=(
            "<b>Новый заказ</b> · из чата\n\n"
            f"{order_details(data)}\n\n"
            f"Telegram ID: <code>{user.id}</code>\n"
            f"Username: {username}"
        ),
    )

    await callback.message.delete()
    await callback.message.answer(
        "Спасибо 🤍 Ваш заказ принят! Мы свяжемся с вами в ближайшее время.",
        reply_markup=main_menu_kb(config.webapp_url),
    )
    await callback.answer()


@router.callback_query(OrderFlow.confirming_order, F.data == "cancel_order")
async def cancel_order(callback: CallbackQuery, state: FSMContext, config: Config) -> None:
    await state.clear()
    await callback.message.delete()
    await callback.message.answer(
        "Заказ отменён.\n\nВы можете начать заново:",
        reply_markup=main_menu_kb(config.webapp_url),
    )
    await callback.answer()
