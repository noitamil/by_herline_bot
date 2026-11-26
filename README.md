# by_herline_bot
Telegram bot for a clothing brand that helps users browse products, receive recommendations, and navigate collections interactively.

Заказ можно оформить двумя способами:
- **в чате** — каталог, карточка товара, выбор размера и анкета прямо в боте;
- **в мини-аппе** — витрина, корзина и оформление в один экран (кнопка «магазин» слева от поля ввода и в главном меню).

Все заказы приходят администратору (`ADMIN_ID`), заказы из мини-аппа дополнительно сохраняются в `data/orders.jsonl`.

## Запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # заполнить BOT_TOKEN и ADMIN_ID
python main.py
```

Бот и веб-сервер мини-аппа запускаются одной командой (`main.py`), мини-апп доступен на `http://localhost:8080`.

## Мини-апп в Telegram

Telegram открывает мини-аппы только по HTTPS. Для локального демо подойдёт туннель:

```bash
cloudflared tunnel --url http://localhost:8080
```

Полученный адрес `https://….trycloudflare.com` впишите в `.env` как `WEBAPP_URL` и перезапустите бота — появятся кнопка «магазин» и кнопки «в корзину» на карточках.
Без `WEBAPP_URL` бот работает как раньше, только с заказом в чате.

## Под другой бренд

- `brand.py` — название, слоган, контакты, категории;
- `data/products.py` и `images/` — товары и фото;
- `handlers/` — тексты бота.

## Демо-ссылка (GitHub Pages)

Статическая версия мини-аппа для показа: https://noitamil.github.io/by_herline_bot/
Витрина, корзина и оформление работают, но заказы там не отправляются — это только демо.

После изменения товаров или вёрстки пересоберите её и закоммитьте папку `docs/`:

```bash
python scripts/build_pages.py
```
