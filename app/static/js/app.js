"use strict";

console.log("Loja carregada.");

/* =========================
   Helpers
========================= */
function clamp(n, min, max) {
  return Math.max(min, Math.min(max, n));
}

function onlyDigits(s) {
  return String(s || "").replace(/\D/g, "");
}

function formatCep(digits8) {
  const d = onlyDigits(digits8).slice(0, 8);
  if (d.length <= 5) return d;
  return d.slice(0, 5) + "-" + d.slice(5);
}

function brl(value) {
  return new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL",
  }).format(Number(value || 0));
}

/* =========================
   1) BOTÕES +/− (apenas fora do carrinho)
   - Serve para página do produto (qty com +/−)
   - No carrinho, quem manda é o bloco AJAX (abaixo)
========================= */
document.addEventListener("click", (e) => {
  const btn = e.target.closest(".qty-btn");
  if (!btn) return;

  // ✅ evita duplicar no carrinho (AJAX já trata)
  if (btn.closest("[data-cart-form]")) return;

  const control = btn.closest(".qty-control");
  const input = control ? control.querySelector(".qty-input") : null;

  if (!control || !input) return;

  const delta = parseInt(btn.dataset.delta || "0", 10);
  const min = input.min === "" ? 0 : parseInt(input.min, 10);
  const max = input.max === "" ? 99 : parseInt(input.max, 10);

  const current = parseInt(input.value || String(min), 10);
  const next = clamp((Number.isNaN(current) ? min : current) + delta, min, max);

  input.value = String(next);

  // Se você quiser auto-submit na página de produto, pode ativar:
  // data-auto-submit="1" + form requestSubmit.
  // Mas no produto normalmente não precisa.
});

/* =========================
   2) Produto: galeria (thumbs)
========================= */
document.addEventListener("click", (e) => {
  const thumb = e.target.closest(".thumb");
  if (!thumb) return;

  const gallery = thumb.closest("[data-gallery]");
  const mainImg = gallery ? gallery.querySelector("#productMainImg") : null;
  const src = thumb.dataset.src;

  if (!gallery || !mainImg || !src) return;

  mainImg.src = src;

  gallery.querySelectorAll(".thumb").forEach((t) => t.classList.remove("is-active"));
  thumb.classList.add("is-active");
});

/* =========================
   3) Frete simulado via backend (/api/frete)
========================= */
async function calcFrete() {
  const page = document.querySelector(".product-page");
  const cepInput = document.querySelector("#shipCep");
  const resultEl = document.querySelector("[data-ship-result]");
  if (!page || !cepInput || !resultEl) return;

  const base = parseFloat(page.dataset.price || "0");
  const cepDigits = onlyDigits(cepInput.value);

  if (cepDigits.length !== 8) {
    resultEl.textContent = "CEP inválido. Use 00000-000.";
    return;
  }

  resultEl.textContent = "Calculando frete...";

  try {
    const res = await fetch("/api/frete", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ cep: cepDigits, base }),
    });

    const data = await res.json().catch(() => null);

    if (!res.ok || !data || !data.ok) {
      resultEl.textContent = "Não foi possível calcular. Verifique o CEP.";
      return;
    }

    try {
      localStorage.setItem("ldc_last_cep", cepDigits);
    } catch (_) {}

    resultEl.textContent = `Entrega estimada: ${data.days} • Frete: ${brl(
      data.shipping
    )} (simulado)`;
  } catch (_) {
    resultEl.textContent = "Erro de rede ao calcular frete.";
  }
}

document.addEventListener("click", (e) => {
  const btn = e.target.closest("[data-ship-calc]");
  if (!btn) return;
  calcFrete();
});

document.addEventListener("input", (e) => {
  const input = e.target.closest("#shipCep");
  if (!input) return;

  const digits = onlyDigits(input.value).slice(0, 8);
  input.value = formatCep(digits);
});

document.addEventListener("keydown", (e) => {
  const input = e.target.closest("#shipCep");
  if (!input) return;

  if (e.key === "Enter") {
    e.preventDefault();
    calcFrete();
  }
});

document.addEventListener("DOMContentLoaded", () => {
  const input = document.querySelector("#shipCep");
  if (!input) return;

  try {
    const saved = localStorage.getItem("ldc_last_cep");
    if (saved && saved.length === 8) input.value = formatCep(saved);
  } catch (_) {}
});

/* =========================
   4) Carrinho AJAX (sem refresh)
   - Atualiza subtotal, total e contador do header
========================= */
function updateCartPill(count) {
  const pill = document.querySelector("[data-cart-count]");
  if (pill) pill.textContent = String(count);
}

function getShippingValue() {
  const el = document.querySelector("[data-cart-shipping]");
  if (!el) return 0;
  const v = parseFloat(el.dataset.shippingValue || "0");
  return Number.isNaN(v) ? 0 : v;
}

function updateCartItemsTotal(total) {
  const el = document.querySelector("[data-cart-items-total]");
  if (el) el.textContent = brl(total);

  const grandEl = document.querySelector("[data-cart-grand]");
  if (grandEl) grandEl.textContent = brl(total + getShippingValue());
}


function updateSubtotal(pid, subtotal) {
  const el = document.querySelector(`[data-subtotal="${pid}"]`);
  if (el) el.innerHTML = `<b>${brl(subtotal)}</b>`;
}

function removeRow(pid) {
  const row = document.querySelector(`[data-product-id="${pid}"]`);
  if (row) row.remove();
}

function renderEmptyCartIfNeeded(state) {
  if (!state || !state.items || state.items.length !== 0) return;

  const form = document.querySelector("[data-cart-form]");
  if (!form) return;

  form.innerHTML = `<div class="card">Seu carrinho está vazio.</div>`;
}

async function apiCartSet(pid, qty) {
  const res = await fetch("/api/carrinho/set", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ id: pid, qty }),
  });

  const data = await res.json().catch(() => null);
  if (!res.ok || !data || !data.ok) throw new Error("api_error");
  return data;
}

async function apiCartRemove(pid) {
  const res = await fetch("/api/carrinho/remove", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ id: pid }),
  });

  const data = await res.json().catch(() => null);
  if (!res.ok || !data || !data.ok) throw new Error("api_error");
  return data;
}

function findItem(state, pid) {
  return (state.items || []).find((it) => Number(it.id) === Number(pid));
}

let cartDebounce = null;

document.addEventListener("click", (e) => {
  const form = e.target.closest("[data-cart-form]");
  if (!form) return; // só ativa AJAX no carrinho

  // REMOVER (AJAX)
  const rm = e.target.closest("[data-remove-id]");
  if (rm) {
    e.preventDefault();
    const pid = parseInt(rm.dataset.removeId || "0", 10);
    if (!pid) return;

    apiCartRemove(pid)
      .then((state) => {
        removeRow(pid);
        updateCartPill(state.cart_count);
        updateCartItemsTotal(state.total);
        renderEmptyCartIfNeeded(state);
      })
      .catch(() => {
        // fallback: submit normal
        const action = rm.getAttribute("formaction");
        const method = rm.getAttribute("formmethod") || "post";
        if (action) form.action = action;
        form.method = method;
        if (typeof form.requestSubmit === "function") form.requestSubmit();
        else form.submit();
      });

    return;
  }

  // +/− (AJAX)
  const btn = e.target.closest(".qty-btn");
  if (!btn) return;

  const row = btn.closest("[data-product-id]");
  const control = btn.closest(".qty-control");
  const input = control ? control.querySelector(".qty-input") : null;
  if (!row || !input) return;

  e.preventDefault();

  const pid = parseInt(row.dataset.productId || "0", 10);
  const delta = parseInt(btn.dataset.delta || "0", 10);

  const min = input.min === "" ? 0 : parseInt(input.min, 10);
  const max = input.max === "" ? 99 : parseInt(input.max, 10);

  const current = parseInt(input.value || String(min), 10);
  let next = (Number.isNaN(current) ? min : current) + delta;
  next = clamp(next, min, max);
  input.value = String(next);

  if (cartDebounce) clearTimeout(cartDebounce);
  cartDebounce = setTimeout(() => {
    apiCartSet(pid, next)
      .then((state) => {
        const item = findItem(state, pid);
        if (!item || item.qty <= 0) removeRow(pid);
        else updateSubtotal(pid, item.subtotal);

        updateCartPill(state.cart_count);
        updateCartItemsTotal(state.total);
        renderEmptyCartIfNeeded(state);
      })
      .catch(() => {
        // fallback: submit normal
        if (typeof form.requestSubmit === "function") form.requestSubmit();
        else form.submit();
      });
  }, 200);
});

document.addEventListener("change", (e) => {
  const form = e.target.closest("[data-cart-form]");
  if (!form) return;

  const input = e.target.closest(".qty-input");
  if (!input) return;

  const row = input.closest("[data-product-id]");
  if (!row) return;

  const pid = parseInt(row.dataset.productId || "0", 10);
  let qty = parseInt(input.value || "0", 10);
  if (Number.isNaN(qty)) qty = 0;
  qty = clamp(qty, 0, 99);
  input.value = String(qty);

  apiCartSet(pid, qty)
    .then((state) => {
      const item = findItem(state, pid);
      if (!item || item.qty <= 0) removeRow(pid);
      else updateSubtotal(pid, item.subtotal);

      updateCartPill(state.cart_count);
      updateCartItemsTotal(state.total);
      renderEmptyCartIfNeeded(state);
    })
    .catch(() => {
      // fallback: submit normal
      if (typeof form.requestSubmit === "function") form.requestSubmit();
      else form.submit();
    });
});


// Carrinho: máscara CEP
document.addEventListener("input", (e) => {
  const input = e.target.closest("#cartCep");
  if (!input) return;
  input.value = formatCep(onlyDigits(input.value));
});

// Carrinho: calcular frete (simulado) via backend e atualizar totals
document.addEventListener("click", async (e) => {
  const btn = e.target.closest("[data-cart-ship-calc]");
  if (!btn) return;

  const cepInput = document.querySelector("#cartCep");
  const resultEl = document.querySelector("[data-cart-ship-result]");
  const shipEl = document.querySelector("[data-cart-shipping]");
  const itemsEl = document.querySelector("[data-cart-items-total]");
  const grandEl = document.querySelector("[data-cart-grand]");

  if (!cepInput || !resultEl || !shipEl || !itemsEl || !grandEl) return;

  const cep = onlyDigits(cepInput.value);
  if (cep.length !== 8) {
    resultEl.textContent = "CEP inválido. Use 00000-000.";
    return;
  }

  resultEl.textContent = "Calculando frete...";

  try {
    const res = await fetch("/api/frete/carrinho", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ cep }),
    });

    const data = await res.json().catch(() => null);
    if (!res.ok || !data || !data.ok) {
      resultEl.textContent = "Não foi possível calcular. Verifique o CEP.";
      return;
    }

    // atualiza DOM
    shipEl.dataset.shippingValue = String(data.shipping);
    shipEl.textContent = brl(data.shipping);
    resultEl.textContent = `Entrega estimada: ${data.days} • Frete: ${brl(data.shipping)} (simulado)`;

    const itemsTotal = Number(onlyDigits(itemsEl.textContent)) / 100 || data.base || 0;
    grandEl.textContent = brl(Number(data.base) + Number(data.shipping));
  } catch (_) {
    resultEl.textContent = "Erro de rede ao calcular frete.";
  }
});

// Checkout: máscara CEP
document.addEventListener("input", (e) => {
  const input = e.target.closest("#checkoutCep");
  if (!input) return;
  input.value = formatCep(onlyDigits(input.value));
});

// Checkout: máscara CEP
document.addEventListener("input", (e) => {
  const input = e.target.closest("#checkoutCep");
  if (!input) return;
  input.value = formatCep(onlyDigits(input.value));
});

// Checkout: calcular frete (sem refresh) e atualizar total na hora
document.addEventListener("click", async (e) => {
  const btn = e.target.closest("[data-checkout-ship-calc]");
  if (!btn) return;

  const cepInput = document.querySelector("#checkoutCep");
  const resultEl = document.querySelector("[data-checkout-ship-result]");
  const shipEl = document.querySelector("[data-checkout-shipping]");
  const daysEl = document.querySelector("[data-checkout-ship-days]");
  const itemsTotalEl = document.querySelector("[data-checkout-items-total]");
  const grandEl = document.querySelector("[data-checkout-grand]");

  if (!cepInput || !resultEl || !shipEl || !daysEl || !itemsTotalEl || !grandEl) return;

  const cep = onlyDigits(cepInput.value);
  if (cep.length !== 8) {
    resultEl.textContent = "CEP inválido. Use 00000-000.";
    return;
  }

  resultEl.textContent = "Calculando frete...";

  // pega total de itens (vem do server)
  const itemsTotal = Number((itemsTotalEl.textContent || "").replace(/[^\d,]/g, "").replace(".", "").replace(",", ".")) || 0;

  try {
    const res = await fetch("/api/frete/carrinho", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ cep }),
    });

    const data = await res.json().catch(() => null);
    if (!res.ok || !data || !data.ok) {
      resultEl.textContent = "Não foi possível calcular. Verifique o CEP.";
      return;
    }

    const shipping = Number(data.shipping) || 0;

    // atualiza UI
    shipEl.textContent = brl(shipping);
    daysEl.textContent = data.days || "";
    grandEl.textContent = brl(itemsTotal + shipping);

    resultEl.textContent = `Entrega estimada: ${data.days} • Frete: ${brl(shipping)} (simulado)`;
  } catch (_) {
    resultEl.textContent = "Erro de rede ao calcular frete.";
  }
});