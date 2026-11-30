# -*- coding: utf-8 -*-
"""指令文件静态完整性校验（SI-01 ~ SI-06，兼容 .egv/manifest.json 与传统 docs/egv-std 布局）。"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path


def _require_python(minimum: tuple[int, int] = (3, 10)) -> None:
    v = sys.version_info
    if v[:2] < minimum:
        sys.stderr.write(
            f"Error: 需要 Python >= {minimum[0]}.{minimum[1]}（当前 {v[0]}.{v[1]}.{v[2]}）\n"
        )
        raise SystemExit(2)


def _discover_context() -> tuple[Path, Path | None]:
    """定位 (project_root, egv_home)。优先从当前目录向上找 .egv/manifest.json。"""
    cwd = Path.cwd().resolve()
    for cand in (cwd, *cwd.parents):
        mf = cand / ".egv" / "manifest.json"
        if mf.is_file():
            try:
                egv_home = json.loads(mf.read_text(encoding="utf-8")).get("egv_home")
                return cand, Path(egv_home).resolve() if egv_home else None
            except (OSError, json.JSONDecodeError, TypeError):
                return cand, None
    # 兼容传统包内布局：从 cwd 或脚本目录向上找 CLAUDE.md
    for start in (cwd, Path(__file__).resolve().parent):
        for cand in (start, *start.parents):
            if (cand / "CLAUDE.md").is_file():
                return cand, None
    return cwd, None


ROOT_PATH, EGV_HOME = _discover_context()
ROOT = str(ROOT_PATH)

_PROJECT_FILES = ["CLAUDE.md", "AGENTS.md"]
_HARNESS_PROJECT_FILES = [
    "project-harness/folder-convention.md",
    "project-harness/project-baseline.md",
]
_ORG_FILES = [
    "org-harness/tdd-spec.md",
    "org-harness/evidence-policy.md",
    "org-harness/agent-capability-rules.md",
    "org-harness/agent-comm.md",
    "org-harness/agent-shell.md",
    "org-harness/harness-rules.md",
    "org-harness/exception-workflow.md",
    "org-harness/plan-spec.md",
    "doc-std/PRD模版.md",
    "doc-std/SAD模版.md",
    "doc-std/FDS模版.md",
    "org-onboarding.md",
    "agent-adaptation.md",
    "skills/intent-restore-forensic/SKILL.md",
    "scripts/hook-remind-intent.py",
    "scripts/hook-session-remind.py",
]

REQUIRED_DIRS = ["artifacts/evidences"]
CHECK_PLAN: list[tuple[str, str]] = [
    ("SI-01", "载体文件齐套"),
    ("SI-01", "根文件名大小写"),
    ("SI-05", "取证目录存在"),
    ("SI-03", "CLAUDE.md 意图条数"),
    ("SI-03", "AGENTS.md 意图条数"),
    ("SI-02", "指针可解析"),
    ("SI-04", "锚点命名规范"),
    ("SI-06", "项目基线占位符"),
]
WARN_SIDS: set[str] = {"SI-06"}
# 支持相对路径 ref:./... 与绝对路径 ref:C:/... 或 ref:/...
POINTER_RE = re.compile(r"ref:((?:\.|[A-Za-z]:/|/)[^#\t\n\r　]+)#([A-Za-z0-9_\-]+)")
MIN_INTENTS = 7

results: list[tuple[str, str, bool, str]] = []


def _logical_to_path(logical: str) -> Path:
    """将逻辑载体名映射到实际磁盘路径（支持 manifest 跨目录模式与旧 docs/egv-std 模式）。"""
    if logical in _PROJECT_FILES:
        return ROOT_PATH / logical
    if EGV_HOME is not None:
        if logical.startswith("project-harness/"):
            return ROOT_PATH / ".egv" / logical.split("/", 1)[1]
        return EGV_HOME / logical
    return ROOT_PATH / "docs" / "egv-std" / logical


def _resolve_pointer_target(raw_path: str) -> Path:
    norm = raw_path.replace("\\", "/")
    if EGV_HOME is not None:
        if norm.startswith("./docs/egv-std/project-harness/"):
            return ROOT_PATH / ".egv" / norm.removeprefix("./docs/egv-std/project-harness/")
        if norm.startswith("./docs/egv-std/"):
            return EGV_HOME / norm.removeprefix("./docs/egv-std/")
        if norm.startswith("./.egv/"):
            return ROOT_PATH / ".egv" / norm.removeprefix("./.egv/")
    if re.match(r"^[A-Za-z]:/", norm) or norm.startswith("/"):
        return Path(norm)
    return ROOT_PATH / norm.lstrip("./")


def _all_logical_files() -> list[str]:
    return [*_PROJECT_FILES, *_HARNESS_PROJECT_FILES, *_ORG_FILES]


def count_total() -> int:
    return len(CHECK_PLAN)


def check(sid: str, name: str, ok: bool, msg: str = "") -> None:
    if (sid, name) not in CHECK_PLAN:
        raise ValueError(f"校验项未登记于 CHECK_PLAN: {sid} {name}")
    results.append((sid, name, ok, msg))


def _read_path(path: Path) -> str | None:
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8")


def run_checks() -> None:
    results.clear()
    logical_files = _all_logical_files()

    missing = [f for f in logical_files if not _logical_to_path(f).is_file()]
    root_names = set(os.listdir(ROOT_PATH)) if ROOT_PATH.is_dir() else set()
    case_bad = [n for n in ("CLAUDE.md", "AGENTS.md") if n not in root_names]
    check("SI-01", "载体文件齐套", not missing, f"缺失: {missing}" if missing else f"{len(logical_files)} 个载体文件齐全")
    check("SI-01", "根文件名大小写", not case_bad,
          "存在小写或其他大小写变体" if case_bad else "CLAUDE.md / AGENTS.md 大写正确")

    missing_dirs = [d for d in REQUIRED_DIRS if not (ROOT_PATH / d).is_dir()]
    check("SI-05", "取证目录存在", not missing_dirs, f"缺失: {missing_dirs}" if missing_dirs else "artifacts/evidences/ 已建")

    intent_counts: dict[str, int] = {}
    for root_contract in ("CLAUDE.md", "AGENTS.md"):
        contract = _read_path(_logical_to_path(root_contract))
        if contract is None:
            check("SI-03", f"{root_contract} 意图条数", False, "文件不存在")
            continue
        in_section = False
        cnt = 0
        for line in contract.splitlines():
            if "组织意图声明" in line:
                in_section = True
                continue
            if in_section and line.startswith("## "):
                break
            if in_section and re.match(r"^\d+\. ", line):
                cnt += 1
        intent_counts[root_contract] = cnt

    for root_contract in ("CLAUDE.md", "AGENTS.md"):
        if root_contract not in intent_counts:
            continue
        count = intent_counts[root_contract]
        other = "AGENTS.md" if root_contract == "CLAUDE.md" else "CLAUDE.md"
        other_count = intent_counts.get(other)
        consistent = other_count is None or count == other_count
        ok = count >= MIN_INTENTS and consistent
        msg = f"实际 {count} 条" + (f"，与 {other}（{other_count} 条）不一致" if not consistent else "")
        check("SI-03", f"{root_contract} 意图条数", ok, msg)

    pointers: dict[tuple[str, str], list[str]] = {}
    for lf in logical_files:
        body = _read_path(_logical_to_path(lf))
        if body is None:
            continue
        for m in POINTER_RE.finditer(body):
            pointers.setdefault((m.group(1), m.group(2)), []).append(lf)

    if not pointers:
        check("SI-02", "指针可解析", False, "未解析到任何指针")
    else:
        bad = []
        for (raw_path, anchor), srcs in sorted(pointers.items()):
            target = _resolve_pointer_target(raw_path)
            body = _read_path(target)
            if body is None:
                bad.append(f"{raw_path}#{anchor} ← {srcs[0]}（目标文件缺失）")
            elif "{#" + anchor + "}" not in body:
                bad.append(f"{raw_path}#{anchor} ← {srcs[0]}（锚点缺失）")
        check("SI-02", "指针可解析", not bad, f"共 {len(pointers)} 个指针" + (f"；失效 {len(bad)} 个: {'; '.join(bad)}" if bad else "，全部有效"))

    anchor_bad = []
    for lf in logical_files:
        body = _read_path(_logical_to_path(lf))
        if body is None:
            continue
        for m in re.finditer(r"\{#([^}]+)\}", body):
            if not re.match(r"^[a-z0-9][a-z0-9\-]*$", m.group(1)):
                anchor_bad.append(f"{lf}: #{m.group(1)}")
    check("SI-04", "锚点命名规范", not anchor_bad, "; ".join(anchor_bad) if anchor_bad else "全部符合")

    baseline = _read_path(_logical_to_path("project-harness/project-baseline.md"))
    placeholder = bool(baseline and (re.search(r"xxx", baseline, re.IGNORECASE) or "{{" in baseline))
    check("SI-06", "项目基线占位符", not placeholder, "仍存在占位符，需替换为真实项目信息" if placeholder else "无占位符")


def _active_warn_sids() -> set[str]:
    sids = set(WARN_SIDS)
    if os.environ.get("EGV_SI_BROWNFIELD") == "1":
        sids.add("SI-03")
    return sids


def summarize(items: list[tuple[str, str, bool, str]]) -> tuple[int, int]:
    warn_sids = _active_warn_sids()
    failed = sum(1 for sid, _, ok, _ in items if not ok and sid not in warn_sids)
    warned = sum(1 for sid, _, ok, _ in items if not ok and sid in warn_sids)
    return failed, warned


def main() -> int:
    run_checks()
    lines = [
        f"{'用例':<8}{'结果':<6}{'校验项':<18}说明",
        "-" * 72,
    ]
    warn_sids = _active_warn_sids()
    for sid, name, ok, msg in results:
        mark = "PASS" if ok else ("WARN" if sid in warn_sids else "FAIL")
        lines.append(f"{sid:<8}{mark:<6}{name:<18}{msg}")
    lines.append("-" * 72)
    failed, warned = summarize(results)
    lines.append(f"合计 {len(results)} 项，失败 {failed} 项（硬失败），警告 {warned} 项（警告级）")
    output = ("\n".join(lines) + "\n").encode("utf-8")
    buf = getattr(sys.stdout, "buffer", None)
    if buf is not None:
        buf.write(output)
    else:
        sys.stdout.write(output.decode("utf-8", errors="replace"))
    return 1 if failed else 0


if __name__ == "__main__":
    _require_python()
    sys.exit(main())
