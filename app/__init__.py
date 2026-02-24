from __future__ import annotations

from flask import Flask
from pathlib import Path
from .config import get_config_class
from .helpers import inject_globals
from .routes import register_routes

BASE_DIR = Path(__file__).resolve().parent
def create_app() -> Flask:
    """
    Factory do Flask app.

    - Carrega config por ambiente (Dev/Staging/Prod)
    - Garante SECRET_KEY em produção (validado em get_config_class)
    - Registra rotas e context processor
    """
    # Importante: template/static ficam relativos ao pacote "app/"
    # (isso funciona quando você moveu templates/ e static/ para app/)
    app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)

    # Carrega a classe de config baseada em APP_ENV
    cfg_cls = get_config_class()
    app.config.from_object(cfg_cls)

    # Em DEV/STAGING, se SECRET_KEY não existir, coloca um fallback para não quebrar sessão/flash.
    # Em PROD, get_config_class já bloqueia se não tiver SECRET_KEY.
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = "dev-secret-key-change-me"

    # Flask usa isso para session/flash
    app.secret_key = app.config["SECRET_KEY"]

    # Injeta globals no Jinja (ex: contagem do carrinho, categorias, etc.)
    app.context_processor(inject_globals)

    # Registra rotas (HTML + APIs)
    register_routes(app)

    return app


__all__ = ["create_app"]