from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

BTN_CANCEL = "✕ отменить заказ"
CANCEL_TEXTS = {BTN_CANCEL, "Отменить заказ"}
BTN_SHARE_PHONE = "📱 отправить мой номер"


def sizes_kb(sizes: list[str]) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"· {s} ·", callback_data=f"size_{s}") for s in sizes],
            [InlineKeyboardButton(text="⟵ назад", callback_data="back_to_product")],
        ]
    )


def confirm_order_kb() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🤍 подтвердить заказ", callback_data="confirm_order")],
            [InlineKeyboardButton(text="✕ отменить", callback_data="cancel_order")],
        ]
    )


def cancel_reply_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=BTN_CANCEL)]], resize_keyboard=True)


def phone_reply_kb() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_SHARE_PHONE, request_contact=True)],
            [KeyboardButton(text=BTN_CANCEL)],
        ],
        resize_keyboard=True,
    )
