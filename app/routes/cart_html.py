from __future__ import annotations

from flask import Flask, flash, redirect, render_template, request, session, url_for

from ..helpers import cart_items, cart_total, find_product, get_cart


def register_cart_html(app: Flask) -> None:
    @app.post("/carrinho/adicionar/<int:pid>")
    def cart_add(pid: int):
        p = find_product(pid)
        if not p:
            flash("Produto inválido.", "error")
            return redirect(url_for("products"))

        qty_raw = request.form.get("qty", "1").strip()
        try:
            qty_i = int(qty_raw)
        except ValueError:
            qty_i = 1
        qty_i = max(1, min(qty_i, 99))

        cart = get_cart()
        try:
            current = int(cart.get(str(pid), 0))
        except (TypeError, ValueError):
            current = 0

        cart[str(pid)] = min(current + qty_i, 99)
        session["cart"] = cart

        flash(f"Adicionado ao carrinho: {p.name}", "success")
        return redirect(url_for("cart"))

    @app.get("/carrinho")
    def cart():
        cart = get_cart()
        items = cart_items(cart)
        total = cart_total(items)
        return render_template("cart.html", items=items, total=total)

    @app.post("/carrinho/atualizar")
    def cart_update():
        cart = get_cart()

        for key, value in request.form.items():
            if not key.startswith("qty_"):
                continue

            pid_str = key.replace("qty_", "", 1)

            try:
                qty_i = int(value)
            except ValueError:
                qty_i = 1

            if qty_i <= 0:
                cart.pop(pid_str, None)
            else:
                cart[pid_str] = min(qty_i, 99)

        session["cart"] = cart
        flash("Carrinho atualizado.", "success")
        return redirect(url_for("cart"))

    @app.post("/carrinho/remover/<int:pid>")
    def cart_remove(pid: int):
        cart = get_cart()
        cart.pop(str(pid), None)
        session["cart"] = cart
        flash("Item removido.", "success")
        return redirect(url_for("cart"))