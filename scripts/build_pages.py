"""Собирает статическую демо-версию мини-аппа в docs/ для GitHub Pages.

Запуск из корня проекта:  python scripts/build_pages.py
В демо-версии работают витрина, корзина и оформление, но заказы не отправляются —
для приёма заказов мини-апп должен открываться с сервера бота (WEBAPP_URL).
"""

import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from brand import BRAND, CATEGORIES  # noqa: E402
from data.products import PRODUCTS  # noqa: E402

OUT = ROOT / "docs"


def main() -> None:
    # Файл CNAME хранит custom domain для GitHub Pages — его сохраняем при пересборке.
    cname = (OUT / "CNAME").read_text() if (OUT / "CNAME").exists() else None
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "static").mkdir(parents=True)
    (OUT / "images").mkdir()

    shutil.copy(ROOT / "webapp" / "index.html", OUT / "index.html")
    for name in ("app.css", "app.js"):
        shutil.copy(ROOT / "webapp" / name, OUT / "static" / name)

    products = []
    for p in PRODUCTS:
        shutil.copy(ROOT / p["photo"], OUT / p["photo"])
        products.append({k: p[k] for k in ("id", "category", "name", "price", "description", "sizes", "photo")})

    catalog = {
        "brand": {k: BRAND[k] for k in ("name", "tagline", "currency", "telegram", "instagram")},
        "categories": [{"id": k, "title": v} for k, v in CATEGORIES.items()],
        "products": products,
    }
    (OUT / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    (OUT / ".nojekyll").touch()
    if cname:
        (OUT / "CNAME").write_text(cname)
    print(f"Готово: {OUT}")


if __name__ == "__main__":
    main()
