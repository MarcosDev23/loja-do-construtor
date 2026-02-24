from __future__ import annotations

from flask import Flask, flash, redirect, render_template, request, session, url_for

from app.helpers import cart_items, cart_total, get_cart, get_shipping_cart


def register_checkout_html(app: Flask) -> None:
    @app.get("/checkout")
    def checkout():
        cart = get_cart()
        items = cart_items(cart)
        if not items:
            flash("Seu carrinho está vazio.", "error")
            return redirect(url_for("products"))

        items_total = cart_total(items)
        shipping, shipping_days = get_shipping_cart(session)
        grand_total = round(items_total + shipping, 2)

        return render_template(
            "checkout.html",
            items=items,
            total=items_total,
            shipping=shipping,
            shipping_days=shipping_days,
            grand_total=grand_total,
        )

    @app.post("/checkout")
    def checkout_post():
        cart = get_cart()
        items = cart_items(cart)
        if not items:
            flash("Seu carrinho está vazio.", "error")
            return redirect(url_for("products"))

        customer = {
            "name": request.form.get("name", "").strip(),
            "email": request.form.get("email", "").strip(),
            "phone": request.form.get("phone", "").strip(),
            "address": request.form.get("address", "").strip(),
            "district": request.form.get("district", "").strip(),
            "city": request.form.get("city", "").strip(),
            "zip": request.form.get("zip", "").strip(),
        }

        if not customer["name"] or not customer["address"] or not customer["city"]:
            flash("Preencha nome e endereço (mínimo).", "error")
            return redirect(url_for("checkout"))

        # Frete calculado, fixa o CEP usado no frete
        ship_data = session.get("shipping_cart")
        if isinstance(ship_data, dict):
            cep_ship = str(ship_data.get("cep", "") or "").strip()
            if cep_ship:
                customer["zip"] = cep_ship

        session["checkout_customer"] = customer
        return redirect(url_for("payment"))