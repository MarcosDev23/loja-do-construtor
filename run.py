from __future__ import annotations

try:
    from dotenv import load_dotenv
except Exception:  # pragma: no cover
    load_dotenv = None

from app import create_app

if load_dotenv:
    load_dotenv()

app = create_app()

if __name__ == "__main__":
    app.run(
        debug=bool(app.config.get("DEBUG", False)),
        host="127.0.0.1",
        port=5000,
    )