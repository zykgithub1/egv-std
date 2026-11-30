# -*- coding: utf-8 -*-
"""Cursor 目录守卫薄壳：将 beforeShellExecution / preToolUse 协议转交 guard_core。

输出：exit 0 + UTF-8 JSON {"permission": "allow"|"deny", ...}。
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

_CORE_PATH = Path(__file__).resolve().with_name("guard_core.py")
_spec = importlib.util.spec_from_file_location("guard_core", _CORE_PATH)
guard_core = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guard_core)


def _tool_call(payload: dict) -> tuple[str, dict]:
    tool_name = str(payload.get("tool_name") or "")
    tool_input = payload.get("tool_input") if isinstance(payload.get("tool_input"), dict) else {}
    command = payload.get("command") or tool_input.get("command")
    if command and tool_name in ("", "Shell", "Bash"):
        return "Bash", {"command": command}
    file_path = tool_input.get("file_path") or tool_input.get("path") or tool_input.get("filePath")
    if not file_path:
        file_path = payload.get("file_path") or payload.get("path") or payload.get("filePath")
    if file_path and tool_name in ("", "Write", "Edit", "Delete", "StrReplace", "EditNotebook", "NotebookEdit"):
        mapped = "NotebookEdit" if tool_name == "NotebookEdit" else "Edit" if tool_name == "Edit" else "Write"
        return mapped, {"file_path": file_path}
    return tool_name, tool_input


def _write_json(obj: dict) -> None:
    raw = (json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8")
    buf = getattr(sys.stdout, "buffer", None)
    if buf is not None:
        buf.write(raw)
    else:
        sys.stdout.write(raw.decode("utf-8", errors="replace"))


def main() -> int:
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8-sig") or "{}")
    except (json.JSONDecodeError, ValueError, UnicodeDecodeError):
        return 0
    cwd = payload.get("cwd") or str(Path.cwd())
    try:
        root = guard_core.resolve_project_root(cwd)
    except FileNotFoundError as exc:
        print(str(exc), file=sys.stderr)
        _write_json({"permission": "allow"})
        return 0
    tool_name, tool_input = _tool_call(payload)
    ok, reason = guard_core.evaluate(tool_name, tool_input, root)
    if ok:
        _write_json({"permission": "allow"})
        return 0
    _write_json({"permission": "deny", "user_message": reason, "agent_message": reason})
    return 0


if __name__ == "__main__":
    sys.exit(main())
