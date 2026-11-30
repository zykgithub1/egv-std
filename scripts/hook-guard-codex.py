# -*- coding: utf-8 -*-
"""PreToolUse 守卫 hook（Codex CLI 协议薄壳）：exit 0 + UTF-8 JSON decision:block。"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path


def _require_python(minimum: tuple[int, int] = (3, 10)) -> None:
    v = sys.version_info
    if v[:2] < minimum:
        sys.stderr.write(
            f"Error: 需要 Python >= {minimum[0]}.{minimum[1]}（当前 {v[0]}.{v[1]}.{v[2]}）\n"
        )
        raise SystemExit(2)


_CORE_PATH = Path(__file__).resolve().with_name("guard_core.py")
_spec = importlib.util.spec_from_file_location("guard_core", _CORE_PATH)
guard_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard_core)


def main() -> int:
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    except (json.JSONDecodeError, ValueError, UnicodeDecodeError):
        print("Error: failed to parse stdin JSON", file=sys.stderr)
        return 0
    cwd = payload.get("cwd") or str(Path.cwd())
    try:
        root = guard_core.resolve_project_root(cwd)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        return 0
    ok, reason = guard_core.evaluate(payload.get("tool_name", ""), payload.get("tool_input", {}), root)
    if ok:
        return 0
    raw = (json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False) + "\n").encode("utf-8")
    buffer = getattr(sys.stdout, "buffer", None)
    if buffer is not None:
        buffer.write(raw)
    else:
        sys.stdout.write(raw.decode("utf-8", errors="replace"))
    return 0


if __name__ == "__main__":
    _require_python()
    sys.exit(main())
