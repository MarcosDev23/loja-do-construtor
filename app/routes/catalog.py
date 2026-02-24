from __future__ import annotations

from flask import Flask, flash, redirect, render_template, request, url_for

from app.produtos import PRODUCTS
from app.helpers import find_product


def register_catalog(app: Flask) -> None:
    @app.get("/")
    def home():
        featured = PRODUCTS[:8]
        return render_template("home.html", featured=featured)

    @app.get("/produtos")
    def products():
        category = request.args.get("category", "").strip()
        room = request.args.get("room", "").strip()
        q = request.args.get("q", "").strip().lower()

        filtered = PRODUCTS

        if category:
            filtered = [p for p in filtered if p.category == category]
        if room:
            filtered = [p for p in filtered if p.room == room]
        if q:
            filtered = [
                p for p in filtered
                if q in p.name.lower() or q in p.short_desc.lower()
            ]

        return render_template(
            "products.html",
            products=filtered,
            category=category,
            room=room,
            q=q,
        )

    @app.get("/produto/<int:pid>")
    def product_page(pid: int):
        p = find_product(pid)
        if not p:
            flash("Produto não encontrado.", "error")
            return redirect(url_for("products"))
        return render_template("product.html", p=p)