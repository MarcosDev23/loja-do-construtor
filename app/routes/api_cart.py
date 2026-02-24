from __future__ import annotations

from flask import Flask, jsonify, request, session

from ..helpers import cart_items, cart_total, cart_count, find_product, get_cart


def register_api_cart(app: Flask) -> None:
    def _cart_state() -> dict:
        cart = get_cart()
        items = cart_items(cart)
        total = cart_total(items)
        return {
            "ok": True,
            "cart_count": cart_count(cart),
            "total": total,
            "items": [
                {"id": p.id, "qty": qty, "subtotal": subtotal}
                for (p, qty, subtotal) in items
            ],
        }

    @app.post("/api/carrinho/set")
    def api_cart_set():
        data = request.get_json(silent=True) or request.form

        try:
            pid = int(data.get("id", 0))
            qty = int(data.get("qty", 0))
        except (TypeError, ValueError):
            return jsonify({"ok": False, "error": "payload_invalido"}), 400

        if not find_product(pid):
            return jsonify({"ok": False, "error": "produto_invalido"}), 404

        qty = max(0, min(qty, 99))

        cart = get_cart()
        if qty <= 0:
            cart.pop(str(pid), None)
        else:
            cart[str(pid)] = qty

        session["cart"] = cart
        return jsonify(_cart_state())

    @app.post("/api/carrinho/remove")
    def api_cart_remove():
        data = request.get_json(silent=True) or request.form

        try:
            pid = int(data.get("id", 0))
        except (TypeError, ValueError):
            return jsonify({"ok": False, "error": "payload_invalido"}), 400

        cart = get_cart()
        cart.pop(str(pid), None)
        session["cart"] = cart
        return jsonify(_cart_state())