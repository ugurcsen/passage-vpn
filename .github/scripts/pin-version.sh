#!/usr/bin/env bash
# Rewrite the image pin so VERSION, docker-compose.yml and .env.example agree.
# Usage: pin-version.sh <old-tag> <new-tag>
# Run from the repository root.
set -euo pipefail

old="${1:?old pin (v*)}"
new="${2:?new pin (v*)}"
case "$old" in
  v*) ;;
  *) echo "old pin must be a v* tag, got: $old" >&2; exit 1 ;;
esac
case "$new" in
  v*) ;;
  *) echo "new pin must be a v* tag, got: $new" >&2; exit 1 ;;
esac

python3 - "$old" "$new" <<'PY'
import pathlib, sys
old, new = sys.argv[1], sys.argv[2]
for name in ("docker-compose.yml", ".env.example"):
    path = pathlib.Path(name)
    text = path.read_text()
    count = text.count(old)
    if count < 1:
        sys.exit(f"{name} does not contain {old}")
    path.write_text(text.replace(old, new))
    print(f"{name}: replaced {count} occurrence(s) of {old}")
pathlib.Path("VERSION").write_text(new + "\n")
print(f"VERSION: {new}")
PY
