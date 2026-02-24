from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Tuple

from flask import session

from .produtos import PRODUCTS, CATEGORIES, ROOMS, Product


# =========================
# Produtos
# =========================
def find_product(pid: int) -> Optional[Product]:
    for p in PRODUCTS:
        if p.id == pid:
            return p
    return None


# =========================
# Carrinho (session)
# =========================
def get_cart() -> Dict[str, int]:
    """
    Retorna o carrinho armazenado em session.

    Formato:
        cart = {"1": 2, "5": 1}  # product_id -> qty
    """
    cart = session.get("cart")
    if not isinstance(cart, dict):
        cart = {}
        session["cart"] = cart
    return cart


def cart_count(cart: Dict[str, int]) -> int:
    total = 0
    for qty in cart.values():
        try:
            total += int(qty)
        except (TypeError, ValueError):
            continue
    return total


def cart_items(cart: Dict[str, int]) -> List[Tuple[Product, int, float]]:
    """Converte o carrinho (session) em uma lista para renderização."""
    items: List[Tuple[Product, int, float]] = []

    for pid_str, qty in cart.items():
        try:
            pid = int(pid_str)
            qty_i = int(qty)
        except (TypeError, ValueError):
            continue

        if qty_i <= 0:
            continue

        p = find_product(pid)
        if not p:
            continue

        items.append((p, qty_i, round(p.price * qty_i, 2)))

    return items


def cart_total(items: List[Tuple[Product, int, float]]) -> float:
    return round(sum(subtotal for _, _, subtotal in items), 2)


# =========================
# Context processor (templates)
# =========================
def inject_globals():
    cart = get_cart()
    return {
        "CATEGORIES": CATEGORIES,
        "ROOMS": ROOMS,
        "cart_count": cart_count(cart),
    }


# =========================
# Frete (simulado)
# =========================
def normalize_cep(raw: str) -> str:
    return "".join(ch for ch in (raw or "") if ch.isdigit())


def calc_shipping(cep_raw: str, base: float) -> tuple[float, str]:
    cep = normalize_cep(cep_raw)
    if len(cep) != 8:
        raise ValueError("cep_invalido")

    first = int(cep[0])

    # regra simples (simulada), determinística
    if first <= 2:
        region_fee = 9.9
        days = "2–3 dias"
    elif first <= 5:
        region_fee = 14.9
        days = "3–5 dias"
    else:
        region_fee = 19.9
        days = "5–8 dias"

    ship = (float(base) * 0.03) + region_fee
    ship = max(9.9, min(39.9, ship))
    ship = round(ship, 2)

    return ship, days


def get_shipping_cart(sess: Mapping[str, Any]) -> tuple[float, str]:
    """
    Lê o frete salvo na sessão (session["shipping_cart"]) e devolve:
    (shipping: float, days: str)

    Retorna (0.0, "") se não existir ou se estiver inválido.
    """
    ship_data = sess.get("shipping_cart")
    if not isinstance(ship_data, dict):
        return 0.0, ""

    raw_shipping = ship_data.get("shipping", 0.0)
    try:
        shipping = float(raw_shipping or 0.0)
    except (TypeError, ValueError):
        shipping = 0.0

    days = str(ship_data.get("days", "") or "")
    return shipping, days