from __future__ import annotations

from typing import Dict

# Armazenamento em memória (MVP). Em produção, use banco de dados.
ORDERS: Dict[str, dict] = {}
