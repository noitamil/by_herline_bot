from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo

from brand import CATEGORIES, format_price
from data.products import PRODUCTS


def shop_button(webapp_url: str, text: str = "🛍 открыть магазин", product_id: str | None = None):
    url = f"{webapp_url}/?p={product_id}" if product_id else webapp_url
    return InlineKeyboardButton(text=text, web_app=WebAppInfo(url=url))


def categories_kb(webapp_url: str | None = None) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(text=f"{title.lower()}  ⟶", callback_data=f"cat_{cat_id}")]
        for cat_id, title in CATEGORIES.items()
    ]
    if webapp_url:
        rows.append([shop_button(webapp_url, "🛍 вся коллекция в магазине")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def products_by_category_kb(category: str) -> InlineKeyboardMarkup:
    rows = [
        [InlineKeyboardButton(
            text=f"{p['name']}  ·  {format_price(p['price'])}",
            callback_data=f"product_{p['id']}",
        )]
        for p in PRODUCTS
        if p["category"] == category
    ]
    rows.append([InlineKeyboardButton(text="⟵ к категориям", callback_data="back_to_categories")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def product_card_kb(product: dict, webapp_url: str | None = None) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text="♡ купить", callback_data=f"buy_{product['id']}")]]
    if webapp_url:
        rows[0].append(shop_button(webapp_url, "🛍 в корзину", product["id"]))
    rows.append([InlineKeyboardButton(text="⟵ назад", callback_data=f"cat_{product['category']}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)
