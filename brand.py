"""Данные бренда для мини-аппа и форматирование цен.

Чтобы показать демо другому бренду, поменяйте значения здесь,
товары в data/products.py и тексты в handlers/.
"""

BRAND = {
    "name": "by herline",
    "tagline": "бренд для тех, кто не вне рамок",
    "currency": "₽",
    "telegram": "@by_herline_shop",
    "instagram": "@by_herline",
}

CATEGORIES = {
    "tshirts": "Футболки",
    "tops": "Топы",
    "dresses": "Платья",
}


def format_price(value: int) -> str:
    return f"{value:,}".replace(",", " ") + f" {BRAND['currency']}"
