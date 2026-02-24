from __future__ import annotations

from flask import Flask

from .routes.catalog import register_catalog
from .routes.cart_html import register_cart_html
from .routes.checkout_html import register_checkout_html
from .routes.payment_order_html import register_payment_order_html
from .routes.api_cart import register_api_cart
from .routes.api_shipping import register_api_shipping


def register_routes(app: Flask) -> None:
    register_catalog(app)
    register_cart_html(app)
    register_checkout_html(app)
    register_payment_order_html(app)
    register_api_shipping(app)
    register_api_cart(app)