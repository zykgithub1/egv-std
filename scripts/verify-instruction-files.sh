#!/usr/bin/env bash
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
if command -v uv >/dev/null 2>&1; then
  exec uv run --no-project python "$SCRIPT_DIR/verify-instruction-files.py" "$@"
elif command -v python3 >/dev/null 2>&1; then
  exec python3 "$SCRIPT_DIR/verify-instruction-files.py" "$@"
elif command -v python >/dev/null 2>&1; then
  exec python "$SCRIPT_DIR/verify-instruction-files.py" "$@"
else
  echo "Error: no Python interpreter found (tried uv, python3, python)" >&2
  exit 1
fi
