#!/usr/bin/env bash
# 仓库根定位：向上查找 CLAUDE.md（根级 scripts/ 实例与 docs/egv-std/scripts/ 包内原位均适用）
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$SCRIPT_DIR"
while [ "$ROOT" != "/" ] && [ ! -f "$ROOT/CLAUDE.md" ]; do
  ROOT="$(dirname "$ROOT")"
done
if [ ! -f "$ROOT/CLAUDE.md" ]; then
  echo "Error: 未找到项目根（向上查找 CLAUDE.md 失败），请在仓库根目录内执行" >&2
  exit 1
fi
cd "$ROOT"
if command -v uv >/dev/null 2>&1; then
  uv run --no-project python -m pytest tests/ -q
elif command -v python3 >/dev/null 2>&1; then
  python3 -m pytest tests/ -q
elif command -v python >/dev/null 2>&1; then
  python -m pytest tests/ -q
else
  echo "Error: no Python interpreter found (tried uv, python3, python)" >&2
  exit 1
fi
