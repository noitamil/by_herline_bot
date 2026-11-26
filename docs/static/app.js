(() => {
  "use strict";

  const tg = window.Telegram && window.Telegram.WebApp;
  const inTelegram = !!(tg && tg.initData);
  const $ = (id) => document.getElementById(id);
  const CART_KEY = "cart_v1";
  if (!inTelegram) document.body.classList.add("browser");

  let catalog = { brand: {}, categories: [], products: [] };
  let cart = loadCart();
  let route = { view: "home" };
  let activeCategory = "all";
  let selectedSize = null;
  let sending = false;
  let staticDemo = false; // открыт со статического хостинга: заказы не отправляются

  // ── Telegram ──────────────────────────────────────────
  if (tg) {
    tg.ready();
    tg.expand();
    try { tg.setHeaderColor("#ffffff"); tg.setBackgroundColor("#ffffff"); tg.setBottomBarColor && tg.setBottomBarColor("#ffffff"); } catch (_) {}
    try { tg.disableVerticalSwipes && tg.disableVerticalSwipes(); } catch (_) {}
    tg.BackButton.onClick(() => history.back());
  }

  const haptic = {
    tap: () => tg && tg.HapticFeedback && tg.HapticFeedback.selectionChanged(),
    ok: () => tg && tg.HapticFeedback && tg.HapticFeedback.notificationOccurred("success"),
    err: () => tg && tg.HapticFeedback && tg.HapticFeedback.notificationOccurred("error"),
  };

  // Главная кнопка: в Telegram — нативная MainButton, в браузере — своя панель снизу.
  let primaryHandler = null;
  if (inTelegram) {
    tg.MainButton.onClick(() => primaryHandler && primaryHandler());
  } else {
    $("bar-btn").addEventListener("click", () => primaryHandler && primaryHandler());
  }
  function primary(text, handler, { loading = false } = {}) {
    primaryHandler = handler;
    if (inTelegram) {
      const mb = tg.MainButton;
      if (!text) { mb.hide(); return; }
      mb.setParams({ text, color: "#0a0a0a", text_color: "#ffffff", is_visible: true, is_active: !loading });
      loading ? mb.showProgress(false) : mb.hideProgress();
    } else {
      $("bar").hidden = !text;
      $("bar-btn").textContent = loading ? "отправляем…" : text || "";
      $("bar-btn").disabled = loading;
    }
  }

  // ── Утилиты ───────────────────────────────────────────
  const fmt = (n) => n.toLocaleString("ru-RU").replace(/,/g, " ") + " " + (catalog.brand.currency || "₽");
  const byId = (id) => catalog.products.find((p) => p.id === id);
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const plural = (n, a, b, c) => { const m = n % 10, h = n % 100; return m === 1 && h !== 11 ? a : m >= 2 && m <= 4 && (h < 12 || h > 14) ? b : c; };

  function loadCart() {
    try { return JSON.parse(localStorage.getItem(CART_KEY)) || []; } catch (_) { return []; }
  }
  function saveCart() {
    try { localStorage.setItem(CART_KEY, JSON.stringify(cart)); } catch (_) {}
  }
  const cartCount = () => cart.reduce((s, i) => s + i.qty, 0);
  const cartTotal = () => cart.reduce((s, i) => s + (byId(i.id) ? byId(i.id).price * i.qty : 0), 0);

  let toastTimer;
  function toast(text) {
    const t = $("toast");
    t.textContent = text;
    t.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => t.classList.remove("show"), 1800);
  }

  // ── Навигация ─────────────────────────────────────────
  function go(view, params = {}, replace = false) {
    const next = { view, ...params };
    replace ? history.replaceState(next, "") : history.pushState(next, "");
    render(next);
  }
  $("back").addEventListener("click", () => history.back());
  window.addEventListener("popstate", (e) => render(e.state || { view: "home" }));

  function render(next) {
    route = next;
    document.querySelectorAll(".view").forEach((v) => (v.hidden = v.id !== "view-" + route.view));
    window.scrollTo(0, 0);
    const canBack = route.view !== "home" && route.view !== "done";
    if (inTelegram) canBack ? tg.BackButton.show() : tg.BackButton.hide();
    else $("back").hidden = !canBack;
    ({ home: renderHome, product: renderProduct, cart: renderCart, checkout: renderCheckout, done: renderDone })[route.view]();
  }

  document.addEventListener("click", (e) => {
    const el = e.target.closest("[data-go]");
    if (el) { haptic.tap(); go(el.dataset.go); }
  });

  // ── Витрина ───────────────────────────────────────────
  function renderHome() {
    $("brand-name").textContent = catalog.brand.name || "";
    $("brand-tagline").textContent = catalog.brand.tagline || "";

    const chips = [{ id: "all", title: "всё" }, ...catalog.categories];
    $("chips").innerHTML = chips
      .map((c) => `<button class="chip" data-cat="${c.id}" aria-pressed="${c.id === activeCategory}">${esc(c.title.toLowerCase())}</button>`)
      .join("");

    const list = catalog.products.filter((p) => activeCategory === "all" || p.category === activeCategory);
    $("grid").innerHTML = list
      .map((p) => {
        const n = cart.filter((i) => i.id === p.id).reduce((s, i) => s + i.qty, 0);
        return `<button class="card" data-product="${p.id}">
          <div class="card-img"><img src="${p.photo}" alt="${esc(p.name)}" loading="lazy">${n ? `<span class="in-cart">в корзине · ${n}</span>` : ""}</div>
          <p class="card-name">${esc(p.name)}</p>
          <p class="card-price">${fmt(p.price)}</p>
        </button>`;
      })
      .join("");

    const b = catalog.brand;
    $("foot").innerHTML = [b.telegram, b.instagram].filter(Boolean).map(esc).join("  ·  ");

    const n = cartCount();
    primary(n ? `корзина · ${n} · ${fmt(cartTotal())}` : "", () => { haptic.tap(); go("cart"); });
  }

  $("chips").addEventListener("click", (e) => {
    const chip = e.target.closest("[data-cat]");
    if (!chip) return;
    haptic.tap();
    activeCategory = chip.dataset.cat;
    renderHome();
  });
  $("grid").addEventListener("click", (e) => {
    const card = e.target.closest("[data-product]");
    if (card) { haptic.tap(); go("product", { id: card.dataset.product }); }
  });

  // ── Карточка товара ───────────────────────────────────
  function renderProduct() {
    const p = byId(route.id);
    if (!p) return go("home", {}, true);
    selectedSize = p.sizes.length === 1 ? p.sizes[0] : null;

    $("pd-img").src = p.photo;
    $("pd-img").alt = p.name;
    const cat = catalog.categories.find((c) => c.id === p.category);
    $("pd-cat").textContent = cat ? cat.title : "";
    $("pd-name").textContent = p.name;
    $("pd-price").textContent = fmt(p.price);
    $("pd-desc").textContent = p.description;
    $("pd-hint").textContent = "выберите размер";
    $("pd-hint").className = "hint";
    renderSizes(p);
    primary("добавить в корзину", () => addToCart(p));
  }

  function renderSizes(p) {
    $("pd-sizes").innerHTML = p.sizes
      .map((s) => `<button class="size" role="radio" data-size="${esc(s)}" aria-checked="${s === selectedSize}">${esc(s)}</button>`)
      .join("");
  }

  $("pd-sizes").addEventListener("click", (e) => {
    const btn = e.target.closest("[data-size]");
    if (!btn) return;
    haptic.tap();
    selectedSize = btn.dataset.size;
    renderSizes(byId(route.id));
    $("pd-hint").textContent = "";
  });

  function addToCart(p) {
    if (!selectedSize) {
      haptic.err();
      const h = $("pd-hint");
      h.className = "hint";
      void h.offsetWidth;
      h.className = "hint warn";
      h.textContent = "сначала выберите размер";
      return;
    }
    const line = cart.find((i) => i.id === p.id && i.size === selectedSize);
    line ? (line.qty = Math.min(10, line.qty + 1)) : cart.push({ id: p.id, size: selectedSize, qty: 1 });
    saveCart();
    haptic.ok();
    toast(`добавлено · ${p.name}, ${selectedSize}`);
    primary(`в корзине ${cartCount()} · оформить`, () => go("cart"));
  }

  // ── Корзина ───────────────────────────────────────────
  function renderCart() {
    cart = cart.filter((i) => byId(i.id));
    const empty = cart.length === 0;
    $("cart-empty").hidden = !empty;
    $("cart-summary").hidden = empty;
    $("cart-list").innerHTML = cart
      .map((i, idx) => {
        const p = byId(i.id);
        return `<div class="line">
          <img src="${p.photo}" alt="">
          <div>
            <p class="line-name">${esc(p.name)}</p>
            <p class="line-meta">размер ${esc(i.size)}</p>
            <div class="qty"><button data-dec="${idx}" aria-label="меньше">−</button><span>${i.qty}</span><button data-inc="${idx}" aria-label="больше">+</button></div>
            <button class="remove" data-del="${idx}">удалить</button>
          </div>
          <div class="line-price">${fmt(p.price * i.qty)}</div>
        </div>`;
      })
      .join("");
    const n = cartCount();
    $("sum-count").textContent = `${n} ${plural(n, "вещь", "вещи", "вещей")}`;
    $("sum-total").textContent = fmt(cartTotal());
    primary(empty ? "" : "оформить заказ", () => { haptic.tap(); go("checkout"); });
  }

  $("cart-list").addEventListener("click", (e) => {
    const t = e.target.closest("button");
    if (!t) return;
    const { inc, dec, del } = t.dataset;
    if (inc !== undefined) cart[inc].qty = Math.min(10, cart[inc].qty + 1);
    else if (dec !== undefined) cart[dec].qty > 1 ? cart[dec].qty-- : cart.splice(dec, 1);
    else if (del !== undefined) cart.splice(del, 1);
    else return;
    haptic.tap();
    saveCart();
    renderCart();
  });

  // ── Оформление ────────────────────────────────────────
  function renderCheckout() {
    if (!cart.length) return go("home", {}, true);
    const form = $("form");
    const u = tg && tg.initDataUnsafe && tg.initDataUnsafe.user;
    if (u) {
      if (!form.first_name.value) form.first_name.value = u.first_name || "";
      if (!form.last_name.value) form.last_name.value = u.last_name || "";
      if (!form.contact.value && u.username) form.contact.value = "@" + u.username;
    }
    $("co-lines").innerHTML = cart
      .map((i) => { const p = byId(i.id); return `<div class="row co-line"><span>${esc(p.name)} · ${esc(i.size)}${i.qty > 1 ? " × " + i.qty : ""}</span><span>${fmt(p.price * i.qty)}</span></div>`; })
      .join("");
    $("co-total").textContent = fmt(cartTotal());
    primary(`подтвердить заказ · ${fmt(cartTotal())}`, submit);
  }

  $("form").addEventListener("input", (e) => e.target.closest(".field").classList.remove("invalid"));

  async function submit() {
    if (sending) return;
    const form = $("form");
    const customer = Object.fromEntries(new FormData(form).entries());
    let ok = true;
    for (const [name, check] of [["first_name", (v) => v.trim()], ["phone", (v) => v.replace(/\D/g, "").length >= 7]]) {
      const valid = check(customer[name] || "");
      form[name].closest(".field").classList.toggle("invalid", !valid);
      if (!valid && ok) { form[name].focus(); ok = false; }
    }
    if (!ok) { haptic.err(); return; }

    const items = cart.map(({ id, size, qty }) => ({ id, size, qty }));

    if (!inTelegram || staticDemo) {
      // Демо: в обычном браузере или на статическом хостинге: заказ не отправляется, т.к. нет подписи Telegram.
      cart = []; saveCart();
      go("done", { number: null, demo: true }, true);
      return;
    }

    sending = true;
    primary("отправляем…", submit, { loading: true });
    try {
      const res = await fetch("api/order", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Telegram-Init-Data": tg.initData },
        body: JSON.stringify({ items, customer }),
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) throw new Error(data.error || "не получилось отправить заказ");
      cart = []; saveCart();
      haptic.ok();
      go("done", { number: data.number }, true);
    } catch (err) {
      haptic.err();
      toast(err.message || "нет связи — попробуйте ещё раз");
      primary(`подтвердить заказ · ${fmt(cartTotal())}`, submit);
    } finally {
      sending = false;
    }
  }

  // ── Готово ────────────────────────────────────────────
  function renderDone() {
    $("done-title").textContent = route.number ? `заказ №${route.number} принят` : "заказ принят";
    $("done-text").textContent = route.demo
      ? "Это демо-версия магазина: в рабочем боте заказ сразу придёт владельцу бренда."
      : "Спасибо 🤍 Мы свяжемся с вами в ближайшее время.";
    primary(inTelegram && !route.demo ? "вернуться в бота" : "к коллекции", () => (inTelegram && !route.demo ? tg.close() : go("home", {}, true)));
  }

  // ── Старт ─────────────────────────────────────────────
  async function init() {
    $("grid").innerHTML = Array.from({ length: 4 }, () => `<div><div class="card-img skeleton"></div><p class="card-name skeleton" style="height:12px;width:70%"></p></div>`).join("");
    try {
      // На сервере бота — живой API; на статическом хостинге (GitHub Pages) — catalog.json и демо-режим.
      const res = await fetch("api/catalog").catch(() => null);
      if (res && res.ok) catalog = await res.json();
      else { catalog = await (await fetch("catalog.json")).json(); staticDemo = true; }
    } catch (_) {
      $("grid").innerHTML = `<p class="muted">не удалось загрузить каталог</p>`;
      return;
    }
    document.title = catalog.brand.name || "Магазин";
    const deep = new URLSearchParams(location.search).get("p") || (tg && tg.initDataUnsafe && tg.initDataUnsafe.start_param);
    history.replaceState({ view: "home" }, "");
    render({ view: "home" });
    if (deep && byId(deep)) go("product", { id: deep });
  }

  init();
})();
