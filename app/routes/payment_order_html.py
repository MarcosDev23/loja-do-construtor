from __future__ import annotations

from uuid import uuid4

from flask import Flask, flash, redirect, render_template, request, session, url_for

from app.helpers import cart_items, cart_total, get_cart, get_shipping_cart
from app.state import ORDERS


def register_payment_order_html(app: Flask) -> None:
    @app.get("/pagamento")
    def payment():
        cart = get_cart()
        items = cart_items(cart)
        if not items:
            # evita frete antigo ficar “pendurado”
            session.pop("shipping_cart", None)
            flash("Seu carrinho está vazio.", "error")
            return redirect(url_for("products"))

        customer = session.get("checkout_customer")
        if not isinstance(customer, dict):
            flash("Complete o checkout primeiro.", "error")
            return redirect(url_for("checkout"))

        items_total = cart_total(items)
        shipping, shipping_days = get_shipping_cart(session)
        grand_total = round(items_total + shipping, 2)

        # opcional: avisar se não calculou frete
        if shipping <= 0:
            flash("Frete não calculado (simulado). Você pode calcular no checkout.", "info")

        return render_template(
            "payment.html",
            items=items,
            total=items_total,
            customer=customer,
            shipping=shipping,
            shipping_days=shipping_days,
            grand_total=grand_total,
        )

    @app.post("/pagamento")
    def payment_post():
        cart = get_cart()
        items = cart_items(cart)
        if not items:
            session.pop("shipping_cart", None)
            flash("Seu carrinho está vazio.", "error")
            return redirect(url_for("products"))

        customer = session.get("checkout_customer")
        if not isinstance(customer, dict):
            flash("Complete o checkout primeiro.", "error")
            return redirect(url_for("checkout"))

        method = request.form.get("method", "pix").strip()
        if method not in ("pix", "card", "boleto"):
            method = "pix"

        order_id = uuid4().hex[:10].upper()

        items_total = cart_total(items)
        shipping, shipping_days = get_shipping_cart(session)
        total = round(items_total + shipping, 2)

        # mantém consistência do CEP usado no frete
        ship_data = session.get("shipping_cart")
        if isinstance(ship_data, dict):
            cep_ship = str(ship_data.get("cep", "") or "").strip()
            if cep_ship:
                customer["zip"] = cep_ship

        ORDERS[order_id] = {
            "id": order_id,
            "customer": customer,
            "items": [
                {"id": p.id, "name": p.name, "price": p.price, "qty": qty, "subtotal": subtotal}
                for (p, qty, subtotal) in items
            ],
            "items_total": items_total,
            "shipping": shipping,
            "shipping_days": shipping_days,
            "total": total,
            "method": method,
            "status": "Aprovado (simulado)",
        }

        # limpa sessão do fluxo de compra
        session["cart"] = {}
        session.pop("shipping_cart", None)
        session.pop("checkout_customer", None)

        return redirect(url_for("order", order_id=order_id))

    @app.get("/pedido/<order_id>")
    def order(order_id: str):
        order_data = ORDERS.get(order_id)
        if not order_data:
            flash("Pedido não encontrado.", "error")
            return redirect(url_for("home"))
        return render_template("order.html", order=order_data)