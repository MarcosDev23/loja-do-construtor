from __future__ import annotations

import os


def _env_bool(name: str, default: bool) -> bool:
    v = os.getenv(name)
    if v is None:
        return default
    v = v.strip().lower()
    return v in ("1", "true", "t", "yes", "y", "on")


class BaseConfig:
    # Ambiente (só informativo)
    APP_ENV: str = os.getenv("APP_ENV", "dev").strip().lower()

    # Segurança básica
    SECRET_KEY: str | None = os.getenv("SECRET_KEY")

    # Cookies/Sessão
    SESSION_COOKIE_HTTPONLY: bool = True
    SESSION_COOKIE_SAMESITE: str = "Lax"
    SESSION_COOKIE_SECURE: bool = False  # DEV por padrão

    # Flask
    DEBUG: bool = False
    TESTING: bool = False


class DevConfig(BaseConfig):
    APP_ENV = "dev"
    DEBUG = True
    SESSION_COOKIE_SECURE = False  # DEV normalmente roda em http://


class StagingConfig(BaseConfig):
    APP_ENV = "staging"
    DEBUG = False
    # staging pode ser https ou não; deixe configurável por env:
    SESSION_COOKIE_SECURE = _env_bool("SESSION_COOKIE_SECURE", False)


class ProdConfig(BaseConfig):
    APP_ENV = "prod"
    DEBUG = False

    # Em produção você normalmente estará em HTTPS:
    # Se quiser simular prod local (HTTP), exporte SESSION_COOKIE_SECURE=0
    SESSION_COOKIE_SECURE = _env_bool("SESSION_COOKIE_SECURE", True)


def get_config_class():
    env = os.getenv("APP_ENV", "dev").strip().lower()

    if env in ("prod", "production"):
        # SECRET_KEY obrigatório e não pode ser vazio
        secret = os.getenv("SECRET_KEY")
        if not secret or not secret.strip():
            raise RuntimeError(
                "SECRET_KEY ausente. Em produção, defina SECRET_KEY no ambiente "
                "(ex: export SECRET_KEY='...')."
            )
        return ProdConfig

    if env in ("staging", "stage"):
        return StagingConfig

    return DevConfig