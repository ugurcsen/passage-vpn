#!/bin/bash
# Rebuilds the complete PassageVPN identity package from scratch.
# Does not touch directions/, which is kept as a Step 1 archive.
set -e
cd "$(dirname "$0")"
ROOT="$(cd .. && pwd)"
if [ ! -x "$ROOT/.venv/bin/python" ]; then
  python3 -m venv "$ROOT/.venv"
  "$ROOT/.venv/bin/pip" install -q fonttools brotli uharfbuzz cairosvg pillow
fi
PY="$ROOT/.venv/bin/python"
$PY typography.py
$PY palette.py
$PY build_assets.py
$PY previews.py
$PY checks.py
echo "build complete"
