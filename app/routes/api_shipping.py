from __future__ import annotations

from flask import Flask, jsonify, request, session

from app.helpers import calc_shipping, cart_items, cart_total, get_cart


def register_api_shipping(app: Flask) -> None:
    @app.post("/api/frete")
    def api_frete():
        payload = request.get_json(silent=True) or request.form

        cep = str(payload.get("cep", "")).strip()
        base_raw = payload.get("base", "")

        try:
            base = float(base_raw)
        except (TypeError, ValueError):
            base = 0.0

        if base <= 0:
            cart = get_cart()
            items = cart_items(cart)
            base = cart_total(items)

        try:
            ship, days = calc_shipping(cep, base)
        except ValueError:
            return jsonify({"ok": False, "error": "cep_invalido"}), 400

        return jsonify({"ok": True, "shipping": ship, "days": days})

    @app.post("/api/frete/carrinho")
    def api_frete_carrinho():
        payload = request.get_json(silent=True) or request.form
        cep = str(payload.get("cep", "")).strip()

        cart = get_cart()
        items = cart_items(cart)
        base = cart_total(items)

        try:
            ship, days = calc_shipping(cep, base)
        except ValueError:
            return jsonify({"ok": False, "error": "cep_invalido"}), 400

        # Salva para checkout/pagamento/pedido
        session["shipping_cart"] = {"cep": cep, "shipping": ship, "days": days}

        return jsonify({"ok": True, "base": base, "shipping": ship, "days": days})