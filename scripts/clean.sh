#!/usr/bin/env bash
set -euo pipefail

# Remove artefatos de execução/testes (não afeta seu código fonte)
rm -rf .pytest_cache || true
find . -name '__pycache__' -type d -prune -exec rm -rf {} +
find . -name '*.pyc' -delete

echo "OK: caches removidos."