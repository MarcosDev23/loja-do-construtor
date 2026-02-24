from __future__ import annotations

from flask import Flask

from .catalog import register_catalog
from .cart_html import register_cart_html
from .checkout_html import register_checkout_html
from .payment_order_html import register_payment_order_html
from .api_shipping import register_api_shipping
from .api_cart import register_api_cart


def register_routes(app: Flask) -> None:
    register_catalog(app)
    register_cart_html(app)
    register_checkout_html(app)
    register_payment_order_html(app)
    register_api_shipping(app)
    register_api_cart(app)


__all__ = ["register_routes"]