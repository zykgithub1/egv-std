# -*- coding: utf-8 -*-
"""PreToolUse 守卫 hook（Claude Code 协议薄壳）：exit 0 放行，exit 2 阻断。"""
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

evaluate = guard_core.evaluate
repo_root = guard_core.repo_root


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
    raw = (reason + "\n").encode("utf-8")
    buf = getattr(sys.stdout, "buffer", None)
    if buf is not None:
        buf.write(raw)
    else:
        sys.stdout.write(reason + "\n")
    return 2


if __name__ == "__main__":
    _require_python()
    sys.exit(main())
