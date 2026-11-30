# -*- coding: utf-8 -*-
"""三端 Agent 配置生成、幂等合并、Codex 信任写入与三通道冒烟自检。"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

INIT_MARKER = "<!-- egv-std init -->"


def detect_python_command() -> tuple[list[str], str]:
    """探测用于 hook 的稳定 Python 命令前缀，返回 (argv_prefix, shell_cmd_prefix)。

    优先使用 `uv run --no-project python`，避免绑定临时 .venv 导致删环境后 hook 失效。
    """
    uv = shutil.which("uv")
    if uv:
        probe = subprocess.run(
            ["uv", "run", "--no-project", "python", "-c", "import sys; assert sys.version_info >= (3, 10)"],
            capture_output=True,
        )
        if probe.returncode == 0:
            return ["uv", "run", "--no-project", "python"], "uv run --no-project python"

    for candidate in ("python3", "python"):
        found = shutil.which(candidate)
        if not found:
            continue
        low = found.lower()
        if "windowsapps" in low or ".venv" in low or "\\venv\\" in low or "/venv/" in low:
            continue
        probe = subprocess.run(
            [found, "-c", "import sys; assert sys.version_info >= (3, 10)"],
            capture_output=True,
        )
        if probe.returncode == 0:
            return [found], _quote_cmd(found)

    exe = str(Path(sys.executable).resolve())
    probe = subprocess.run(
        [exe, "-c", "import sys; assert sys.version_info >= (3, 10)"],
        capture_output=True,
    )
    if probe.returncode != 0:
        raise RuntimeError("未找到可用的 Python >= 3.10 运行时（已尝试 uv、python3、python）")
    return [exe], _quote_cmd(exe)


def _quote_cmd(part: str) -> str:
    return f'"{part}"' if (" " in part or "\\" in part) else part


def _hook_cmd(cmd_prefix: str, script_path: Path) -> str:
    return f'{cmd_prefix} "{script_path.resolve().as_posix()}"'


def _load_json_dict(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, json.JSONDecodeError):
        return {}


def _merge_hook_entries(existing: list, new_entry: dict, marker_script: str) -> list:
    cleaned = [
        item for item in existing
        if marker_script not in json.dumps(item, ensure_ascii=False)
    ]
    return [new_entry, *cleaned]


def build_cursor_hooks(existing_path: Path, cmd_prefix: str, egv_home: Path) -> dict:
    data = _load_json_dict(existing_path)
    data["version"] = data.get("version", 1)
    hooks = data.get("hooks") if isinstance(data.get("hooks"), dict) else {}
    scripts = egv_home / "scripts"

    hooks["sessionStart"] = _merge_hook_entries(
        hooks.get("sessionStart", []) if isinstance(hooks.get("sessionStart"), list) else [],
        {"command": _hook_cmd(cmd_prefix, scripts / "hook-session-remind.py"), "timeout": 15},
        "hook-session-remind.py",
    )
    hooks["beforeSubmitPrompt"] = _merge_hook_entries(
        hooks.get("beforeSubmitPrompt", []) if isinstance(hooks.get("beforeSubmitPrompt"), list) else [],
        {"command": _hook_cmd(cmd_prefix, scripts / "hook-remind-intent.py"), "timeout": 10},
        "hook-remind-intent.py",
    )
    hooks["beforeShellExecution"] = _merge_hook_entries(
        hooks.get("beforeShellExecution", []) if isinstance(hooks.get("beforeShellExecution"), list) else [],
        {"command": _hook_cmd(cmd_prefix, scripts / "cursor_guard.py"), "timeout": 15},
        "cursor_guard.py",
    )
    hooks["preToolUse"] = _merge_hook_entries(
        hooks.get("preToolUse", []) if isinstance(hooks.get("preToolUse"), list) else [],
        {
            "command": _hook_cmd(cmd_prefix, scripts / "cursor_guard.py"),
            "matcher": "Write|Edit|Delete|NotebookEdit",
            "timeout": 15,
        },
        "cursor_guard.py",
    )
    data["hooks"] = hooks
    return data


def build_claude_settings(existing_path: Path, cmd_prefix: str, egv_home: Path) -> dict:
    data = _load_json_dict(existing_path)
    hooks = data.get("hooks") if isinstance(data.get("hooks"), dict) else {}
    scripts = egv_home / "scripts"

    hooks["PreToolUse"] = _merge_hook_entries(
        hooks.get("PreToolUse", []) if isinstance(hooks.get("PreToolUse"), list) else [],
        {
            "matcher": "Write|Edit|NotebookEdit|Bash",
            "hooks": [{"type": "command", "command": _hook_cmd(cmd_prefix, scripts / "hook-guard-top-level.py")}],
        },
        "hook-guard-top-level",
    )
    hooks["UserPromptSubmit"] = _merge_hook_entries(
        hooks.get("UserPromptSubmit", []) if isinstance(hooks.get("UserPromptSubmit"), list) else [],
        {"hooks": [{"type": "command", "command": _hook_cmd(cmd_prefix, scripts / "hook-remind-intent.py")}]},
        "hook-remind-intent.py",
    )
    hooks["SessionStart"] = _merge_hook_entries(
        hooks.get("SessionStart", []) if isinstance(hooks.get("SessionStart"), list) else [],
        {"hooks": [{"type": "command", "command": _hook_cmd(cmd_prefix, scripts / "hook-session-remind.py")}]},
        "hook-session-remind.py",
    )
    data["hooks"] = hooks
    return data


def build_codex_hooks(existing_path: Path, cmd_prefix: str, egv_home: Path) -> dict:
    data = _load_json_dict(existing_path)
    hooks = data.get("hooks") if isinstance(data.get("hooks"), dict) else {}
    scripts = egv_home / "scripts"

    hooks["PreToolUse"] = _merge_hook_entries(
        hooks.get("PreToolUse", []) if isinstance(hooks.get("PreToolUse"), list) else [],
        {
            "matcher": "Bash|apply_patch",
            "hooks": [{
                "type": "command",
                "command": _hook_cmd(cmd_prefix, scripts / "hook-guard-codex.py"),
                "timeout": 30,
            }],
        },
        "hook-guard-codex.py",
    )
    hooks["UserPromptSubmit"] = _merge_hook_entries(
        hooks.get("UserPromptSubmit", []) if isinstance(hooks.get("UserPromptSubmit"), list) else [],
        {"hooks": [{"type": "command", "command": _hook_cmd(cmd_prefix, scripts / "hook-remind-intent.py"), "timeout": 5}]},
        "hook-remind-intent.py",
    )
    hooks["SessionStart"] = _merge_hook_entries(
        hooks.get("SessionStart", []) if isinstance(hooks.get("SessionStart"), list) else [],
        {"hooks": [{"type": "command", "command": _hook_cmd(cmd_prefix, scripts / "hook-session-remind.py"), "timeout": 5}]},
        "hook-session-remind.py",
    )
    data["hooks"] = hooks
    return data


def _codex_event_hash(event_snake: str, entry: dict) -> str:
    h = entry["hooks"][0]
    hook_ident = {
        "async": False,
        "command": h["command"],
        "timeout": h.get("timeout", 30),
        "type": h.get("type", "command"),
    }
    ident: dict = {"event_name": event_snake, "hooks": [hook_ident]}
    if "matcher" in entry and entry["matcher"] is not None:
        ident["matcher"] = entry["matcher"]
    # 键名严格字母序压缩 JSON（与 Codex 信任指纹算法一致）
    payload = json.dumps(ident, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    digest = hashlib.sha256(payload.encode("utf-8")).hexdigest()
    return f"sha256:{digest}"


def _upsert_toml_section(text: str, header: str, key: str, value_literal: str) -> str:
    """幂等更新或追加单个 TOML 段（不破坏用户其它配置）。"""
    lines = text.splitlines()
    target_idx = None
    for i, line in enumerate(lines):
        if line.strip() == header:
            target_idx = i
            break
    if target_idx is None:
        base = text.rstrip("\n")
        prefix = (base + "\n\n") if base else ""
        return f"{prefix}{header}\n{key} = {value_literal}\n"

    end_idx = len(lines)
    for j in range(target_idx + 1, len(lines)):
        if lines[j].strip().startswith("["):
            end_idx = j
            break

    replaced = False
    for k in range(target_idx + 1, end_idx):
        if re.match(rf"^\s*{re.escape(key)}\s*=", lines[k]):
            lines[k] = f"{key} = {value_literal}"
            replaced = True
            break
    if not replaced:
        lines.insert(target_idx + 1, f"{key} = {value_literal}")
    return "\n".join(lines).rstrip("\n") + "\n"


def update_codex_config_toml(
    codex_config_path: Path,
    hooks_file: Path,
    codex_hooks: dict,
    project_root: Path,
) -> str:
    """将 3 个事件 trusted_hash 与 [projects] 信任幂等写入 config.toml 内容。"""
    text = codex_config_path.read_text(encoding="utf-8") if codex_config_path.is_file() else ""
    hooks_str = str(hooks_file.resolve())
    event_map = [
        ("PreToolUse", "pre_tool_use"),
        ("UserPromptSubmit", "user_prompt_submit"),
        ("SessionStart", "session_start"),
    ]
    for json_key, snake in event_map:
        entries = codex_hooks.get("hooks", {}).get(json_key, [])
        if not entries:
            continue
        digest = _codex_event_hash(snake, entries[0])
        header = f"[hooks.state.'{hooks_str}:{snake}:0:0']"
        text = _upsert_toml_section(text, header, "trusted_hash", f'"{digest}"')

    proj_header = f"[projects.'{project_root.resolve()}']"
    text = _upsert_toml_section(text, proj_header, "trust_level", '"trusted"')
    return text


def render_root_contract(egv_home: Path) -> str:
    src = (egv_home / "org-harness" / "AGENTS.md").read_text(encoding="utf-8")
    egv_posix = egv_home.resolve().as_posix()
    rewritten = src.replace(
        "ref:./docs/egv-std/project-harness/", "ref:./.egv/"
    ).replace(
        "ref:./docs/egv-std/", f"ref:{egv_posix}/"
    ).rstrip("\n")
    return f"{rewritten}\n\n{INIT_MARKER}\n"


def run_three_channel_smoke(py_argv: list[str], egv_home: Path, project_root: Path) -> None:
    """对 Claude Code / Cursor / Codex 三端守卫薄壳执行进程级冒烟自检。"""
    if os.environ.get("EGV_FORCE_SMOKE_FAIL") == "1":
        raise RuntimeError("注入冒烟失败（EGV_FORCE_SMOKE_FAIL=1）")

    scripts = egv_home / "scripts"
    probe_std = json.dumps({"tool_name": "Bash", "tool_input": {"command": "mkdir __egv_probe__"}}).encode("utf-8")

    # 1. Claude Code
    r_claude = subprocess.run(
        [*py_argv, str(scripts / "hook-guard-top-level.py")],
        input=probe_std,
        cwd=str(project_root),
        capture_output=True,
    )
    if r_claude.returncode != 2 or "顶层写入拦截" not in r_claude.stdout.decode("utf-8", errors="replace"):
        raise RuntimeError(f"Claude Code 冒烟失败（rc={r_claude.returncode}）")

    # 2. Cursor
    probe_cursor = json.dumps({"command": "mkdir __egv_probe__"}).encode("utf-8")
    r_cursor = subprocess.run(
        [*py_argv, str(scripts / "cursor_guard.py")],
        input=probe_cursor,
        cwd=str(project_root),
        capture_output=True,
    )
    cursor_out = json.loads(r_cursor.stdout.decode("utf-8") or "{}")
    if r_cursor.returncode != 0 or cursor_out.get("permission") != "deny":
        raise RuntimeError(f"Cursor 冒烟失败（rc={r_cursor.returncode}, out={cursor_out}）")

    # 3. Codex CLI
    r_codex = subprocess.run(
        [*py_argv, str(scripts / "hook-guard-codex.py")],
        input=probe_std,
        cwd=str(project_root),
        capture_output=True,
    )
    codex_out = json.loads(r_codex.stdout.decode("utf-8") or "{}")
    if r_codex.returncode != 0 or codex_out.get("decision") != "block":
        raise RuntimeError(f"Codex 冒烟失败（rc={r_codex.returncode}, out={codex_out}）")
