#!/usr/bin/env bash
# Fabrique le jeu et le découpe pour Cloudflare. Lancé par « wrangler deploy » (wrangler.jsonc).
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m venv dist/venv
dist/venv/bin/pip install --quiet --disable-pip-version-check -r requirements.txt
dist/venv/bin/python -I art/build.py
dist/venv/bin/python -I outils/assembler.py
dist/venv/bin/python -I site/split.py
