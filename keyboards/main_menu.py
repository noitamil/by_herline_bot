from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, WebAppInfo

# Тексты кнопок — ваши, сверху только лёгкое оформление.
BTN_SHOP = "🛍 магазин · корзина"
BTN_CATALOG = "✦ хочу познакомиться с айтемами!"
BTN_DELIVERY = "◌ хочу узнать про доставку и оплату!"
BTN_CONTACT = "✉ хочу связаться с вами!"

# Старые тексты кнопок: у пользователей в чате может остаться прежняя клавиатура,
# поэтому бот понимает оба варианта.
CATALOG_TEXTS = {BTN_CATALOG, "хочу познакомиться с айтемами!"}
DELIVERY_TEXTS = {BTN_DELIVERY, "хочу узнать про доставку и оплату!"}
CONTACT_TEXTS = {BTN_CONTACT, "хочу связаться с вами!"}


def main_menu_kb(webapp_url: str | None = None) -> ReplyKeyboardMarkup:
    rows = []
    if webapp_url:
        rows.append([KeyboardButton(text=BTN_SHOP, web_app=WebAppInfo(url=webapp_url))])
    rows += [
        [KeyboardButton(text=BTN_CATALOG)],
        [KeyboardButton(text=BTN_DELIVERY)],
        [KeyboardButton(text=BTN_CONTACT)],
    ]
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)
