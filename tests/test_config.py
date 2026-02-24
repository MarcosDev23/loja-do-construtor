from __future__ import annotations

import os
import pytest

from app import create_app


def test_prod_config_fails_without_secret_key(monkeypatch):
    # força ambiente prod e remove SECRET_KEY
    monkeypatch.setenv("APP_ENV", "prod")
    monkeypatch.delenv("SECRET_KEY", raising=False)

    with pytest.raises(RuntimeError):
        create_app()


def test_prod_debug_is_false(monkeypatch):
    monkeypatch.setenv("APP_ENV", "prod")
    monkeypatch.setenv("SECRET_KEY", "super-secret-key-for-tests")
    # para não quebrar a sessão no http local durante este teste:
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "0")

    app = create_app()

    assert app.config["DEBUG"] is False
    assert app.debug is False
    assert app.config["SESSION_COOKIE_HTTPONLY"] is True
    assert app.config["SESSION_COOKIE_SAMESITE"] == "Lax"