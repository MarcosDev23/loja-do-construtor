from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

# ✅ garante que a raiz do projeto (onde existe a pasta "app/") entra no sys.path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import create_app  # noqa: E402


@pytest.fixture()
def app():
    # Garante uma SECRET_KEY previsível durante testes
    os.environ.setdefault("SECRET_KEY", "test-secret-key")

    application = create_app()
    application.config.update(TESTING=True)

    yield application


@pytest.fixture()
def client(app):
    return app.test_client()