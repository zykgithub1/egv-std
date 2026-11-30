# -*- coding: utf-8 -*-
"""目录守卫规则引擎（Claude Code / Cursor / Codex 三平台共用核心）。

平台协议薄壳：
- hook-guard-top-level.py：Claude Code PreToolUse（exit 2 + UTF-8 纯文本 stdout）
- cursor_guard.py：Cursor PreToolUse / beforeShellExecution（exit 0 + JSON permission）
- hook-guard-codex.py：Codex CLI PreToolUse（exit 0 + UTF-8 JSON decision:block）
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

ROOT_ALLOWLIST = {"CLAUDE.md", "AGENTS.md", ".egv"}
_CREATE_CMD_RE = re.compile(
    r"\b(mkdir|New-Item|touch|mv|Move-Item|Copy-Item|cp|rm|Remove-Item"
    r"|Set-Content|Add-Content|Clear-Content|Out-File"
    r"|del|rd|erase|copy|move)\b"
)
_PATH_TOKEN_RE = re.compile(r"\"[^\"]+\"|'[^']+'|[A-Za-z0-9_.\u4e00-\u9fff][A-Za-z0-9_./\\:\-\u4e00-\u9fff]*")
_MSG_FLAG_RE = re.compile(
    r"-{1,2}m(?:essage)?(?:\s+|=)(?:\"[^\"]*\"|'[^']*'|\S+)", re.IGNORECASE
)
_CMDLET_TOKEN_RE = re.compile(r"^[A-Z][a-z]+-[A-Za-z]+$")
_SKIP_TOKENS = {
    "-p", "-r", "-R", "-f", "-force", "-Recurse", "-Force",
    "Directory", "File", "-Path", "-path", "-ItemType", "-Value", "-value",
    "mkdir", "New-Item", "touch", "mv", "Move-Item", "Copy-Item", "cp", "rm", "Remove-Item",
    "Set-Content", "Add-Content", "Clear-Content", "Out-File",
    "del", "rd", "erase", "copy", "move",
}
_REDIRECT_RE = re.compile(r"(?<![\w&])>>?\s*(\"[^\"]+\"|'[^']+'|[^\s;&|]+)")
_PATCH_PATH_RE = re.compile(r"^\*\*\*\s+(?:Add|Update|Delete)\s+File:\s*(.+?)\s*$|^\*\*\*\s+Move to:\s*(.+?)\s*$", re.MULTILINE)

_PROTECTED_SUBDIRS: dict[Path, frozenset[str]] = {}


def resolve_project_root(cwd: Path | str | None = None) -> Path:
    """自当前工作目录向上查找项目根（优先 .egv/manifest.json，兼容旧 docs/egv-std 布局）。

    严禁从脚本路径反推项目根，避免将本机 EGV_HOME 误判为业务项目根。
    """
    start = Path(cwd).resolve() if cwd is not None else Path.cwd().resolve()
    for cand in (start, *start.parents):
        if (cand / ".egv" / "manifest.json").is_file():
            return cand
    for cand in (start, *start.parents):
        if (cand / "CLAUDE.md").is_file() and (
            (cand / "docs" / "egv-std").is_dir() or (cand / "egv-std").is_dir()
        ):
            return cand
    raise FileNotFoundError(
        f"未找到已接入 egv-std 的项目根（从 {start} 向上未发现 .egv/manifest.json）。请在项目根目录执行 egv init。"
    )


def repo_root(start: Path) -> Path:
    """兼容旧调用方：优先 resolve_project_root(start)，找不到再按 CLAUDE.md 查找。"""
    try:
        return resolve_project_root(start)
    except FileNotFoundError:
        for cand in (start, *start.parents):
            if (cand / "CLAUDE.md").is_file():
                return cand
        return start.parent


def load_manifest(root: Path) -> dict:
    """读取项目 .egv/manifest.json（不存在或损坏时返回空字典）。"""
    mf = root / ".egv" / "manifest.json"
    if not mf.is_file():
        return {}
    try:
        return json.loads(mf.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, TypeError):
        return {}


def load_egv_home(root: Path) -> Path | None:
    """返回本机组织包 EGV_HOME 路径（优先 manifest.egv_home，其次环境变量 EGV_HOME）。"""
    mf = load_manifest(root)
    raw = mf.get("egv_home") or os.environ.get("EGV_HOME")
    if not raw:
        return None
    return Path(raw).resolve()


def guard_config_path(root: Path) -> Path:
    """定位 guard-config.json：优先 .egv/guard-config.json，兼容旧布局。"""
    candidates = (
        root / ".egv" / "guard-config.json",
        root / "docs" / "egv-std" / "project-harness" / "guard-config.json",
        root / "egv-std" / "project-harness" / "guard-config.json",
    )
    for path in candidates:
        if path.exists():
            return path
    return candidates[0]


def load_protected_subdirs(root: Path) -> frozenset[str]:
    """读取受保护子目录列表（按配置文件路径缓存，解析失败降级为空集合）。"""
    config_path = guard_config_path(root)
    if config_path in _PROTECTED_SUBDIRS:
        return _PROTECTED_SUBDIRS[config_path]
    if not config_path.exists():
        _PROTECTED_SUBDIRS[config_path] = frozenset()
        return _PROTECTED_SUBDIRS[config_path]
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
        _PROTECTED_SUBDIRS[config_path] = frozenset(data.get("protected_subdirs", []))
    except (json.JSONDecodeError, OSError, TypeError):
        _PROTECTED_SUBDIRS[config_path] = frozenset()
    return _PROTECTED_SUBDIRS[config_path]


def _norm_abs_str(raw: str, base: Path) -> str:
    s = raw.strip().strip("'\"").replace("\\", "/")
    if not s:
        return ""
    if re.match(r"^[A-Za-z]:/", s) or s.startswith("/"):
        norm = os.path.normpath(s).replace("\\", "/")
    else:
        norm = os.path.normpath(str(base / s)).replace("\\", "/")
    return norm.rstrip("/")


def _is_within_egv_home(raw: str, root: Path) -> bool:
    egv_home = load_egv_home(root)
    if egv_home is None:
        return False
    target = _norm_abs_str(raw, root)
    home = str(egv_home).replace("\\", "/").rstrip("/")
    if not target or not home:
        return False
    t_cmp = target.lower() if os.name == "nt" else target
    h_cmp = home.lower() if os.name == "nt" else home
    return t_cmp == h_cmp or t_cmp.startswith(h_cmp + "/")


def _egv_home_block_reason(raw: str) -> str:
    return (
        f"[组织包写入拦截] 目标路径「{raw.strip()}」位于本机只读组织包 EGV_HOME。"
        "项目会话禁止修改共享组织规范，如需调整项目配置请编辑 .egv/。"
    )


def _parse_rel_path(token: str) -> list[str] | None:
    token = token.strip().strip("'\"")
    if not token or token.startswith("-"):
        return None
    if re.match(r"^[A-Za-z]:[\\/]", token) or token.startswith(("/", "\\\\")):
        return None
    parts = [p for p in re.split(r"[\\/]+", token) if p and p not in (".", "..")]
    return parts or None


def _norm_first_segment(token: str) -> str | None:
    token = token.strip().strip("'\"")
    if not token or token.startswith("-") or token in _SKIP_TOKENS:
        return None
    if re.match(r"^[A-Za-z]:[\\/]", token) or token.startswith(("/", "\\\\")):
        return None
    parts = [p for p in re.split(r"[\\/]+", token) if p and p not in (".", "..")]
    return parts[0] if parts else None


def _is_egv_std_protected(parts: list[str]) -> bool:
    if len(parts) >= 3 and parts[0] == "docs" and parts[1] == "egv-std":
        return parts[2] != "project-harness"
    if len(parts) >= 2 and parts[0] == "egv-std":
        return parts[1] != "project-harness"
    return False


def _egv_std_block_reason(parts: list[str]) -> str:
    target = "/".join(parts)
    return (
        f"[组织包写入拦截] 目标路径「{target}」位于组织只读规范源。"
        "org-onboarding.md #readonly-org-harness：项目侧只读，如需变更请走例外审批。"
    )


def _extract_rel_parts(raw: str, root: Path) -> list[str] | None:
    s = raw.strip().strip("'\"").replace("\\", "/")
    root_str = str(root.resolve()).replace("\\", "/").rstrip("/")
    mount_m = re.match(r"^/(?:cygdrive|mnt)/([a-z])/", root_str)
    if mount_m and re.match(r"^[A-Za-z]:/", s) and s[0].lower() == mount_m.group(1):
        s = mount_m.group(0) + s[2:].lstrip("/")
    s_cmp = s.lower() if os.name == "nt" else s
    r_cmp = root_str.lower() if os.name == "nt" else root_str
    if s_cmp.startswith(r_cmp + "/"):
        rel = s[len(root_str) + 1:]
        parts = [p for p in rel.split("/") if p and p not in (".", "..")]
        return parts or None
    if not re.match(r"^[A-Za-z]:", s) and not s.startswith("/"):
        parts = [p for p in s.split("/") if p and p not in (".", "..")]
        return parts or None
    return None


def check_bash(command: str, root: Path) -> tuple[bool, str]:
    """检查 shell 命令是否违反守卫规则，返回 (放行, 阻断原因)。"""
    protected = load_protected_subdirs(root)

    for m in _REDIRECT_RE.finditer(command):
        raw_target = m.group(1)
        if _is_within_egv_home(raw_target, root):
            return False, _egv_home_block_reason(raw_target)
        parts = _parse_rel_path(raw_target)
        if parts and _is_egv_std_protected(parts):
            return False, _egv_std_block_reason(parts)

    for segment in re.split(r"[;&|]", command):
        segment = _MSG_FLAG_RE.sub(" ", segment)
        segment = re.sub(r"(?<=\s)/[A-Za-z](?=\s|$)", " ", segment)
        if not _CREATE_CMD_RE.search(segment):
            continue
        segment = re.sub(r"(?<=\s)-\S+", " ", segment)
        for token in _PATH_TOKEN_RE.findall(segment):
            if _CMDLET_TOKEN_RE.match(token):
                continue
            if _is_within_egv_home(token, root):
                return False, _egv_home_block_reason(token)
            first = _norm_first_segment(token)
            if first is None or first in ROOT_ALLOWLIST:
                continue
            parts = _parse_rel_path(token)
            if parts is None:
                continue
            if _is_egv_std_protected(parts):
                return False, _egv_std_block_reason(parts)
            if len(parts) == 1:
                if not (root / first).exists():
                    return False, (
                        f"[顶层写入拦截] 命令将创建项目根目录新条目「{first}」。"
                        "folder-convention.md #folder-change：新增顶层目录/文件须人工评估批准。"
                    )
                continue
            if parts[0] in protected and not root.joinpath(*parts).exists():
                return False, (
                    f"[二级目录写入拦截] 命令将在受保护子目录「{parts[0]}」下"
                    f"创建新条目「{'/'.join(parts[1:])}」。"
                    "guard-config.json：该目录受保护，其下创建新目录须经人工评估批准。"
                )
    return True, ""


def check_file_write(tool_input: dict, root: Path) -> tuple[bool, str]:
    """检查文件写工具目标是否违反守卫规则，返回 (放行, 阻断原因)。"""
    raw = tool_input.get("file_path") or ""
    if not raw:
        return True, ""
    if _is_within_egv_home(raw, root):
        return False, _egv_home_block_reason(raw)
    rel_parts = _extract_rel_parts(raw, root)
    if rel_parts is None:
        return True, ""
    if _is_egv_std_protected(rel_parts):
        return False, _egv_std_block_reason(rel_parts)
    parts = tuple(rel_parts)
    missing_idx = None
    for i, seg in enumerate(parts):
        if seg in ROOT_ALLOWLIST:
            return True, ""
        if not root.joinpath(*parts[: i + 1]).exists():
            missing_idx = i
            break
    if missing_idx is None:
        return True, ""
    if missing_idx == 0:
        return False, (
            f"[顶层写入拦截] 禁止在项目根目录新建「{parts[0]}」。"
            "folder-convention.md #folder-change：顶层条目须人工评估批准。"
        )
    protected = load_protected_subdirs(root)
    if missing_idx == 1 and parts[0] in protected:
        return False, (
            f"[二级目录写入拦截] 禁止在受保护子目录「{parts[0]}」下新建「{parts[1]}」。"
            "guard-config.json：该目录受保护，其下创建新目录须经人工评估批准。"
        )
    return True, ""


def check_apply_patch(tool_input: dict, root: Path) -> tuple[bool, str]:
    """检查 Codex apply_patch 文本中涉及的所有目标文件路径。"""
    text = (
        tool_input.get("input")
        or tool_input.get("patch")
        or tool_input.get("command")
        or ""
    )
    if not isinstance(text, str) or not text:
        return True, ""
    for m in _PATCH_PATH_RE.finditer(text):
        path_str = (m.group(1) or m.group(2) or "").strip()
        if not path_str:
            continue
        ok, reason = check_file_write({"file_path": path_str}, root)
        if not ok:
            return False, reason
    return True, ""


def evaluate(tool_name: str, tool_input: dict, root: str | Path) -> tuple[bool, str]:
    """按工具名分发检查（未覆盖工具一律放行）。"""
    root_path = Path(root)
    if tool_name in ("Write", "Edit", "NotebookEdit"):
        return check_file_write(tool_input, root_path)
    if tool_name == "Bash":
        return check_bash(tool_input.get("command", ""), root_path)
    if tool_name == "apply_patch":
        return check_apply_patch(tool_input, root_path)
    return True, ""
