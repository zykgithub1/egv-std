# -*- coding: utf-8 -*-
"""跨目录守卫（guard_core）、三端协议薄壳及提醒 hook 单元测试。"""
from __future__ import annotations

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = SCRIPTS_DIR.parent


def _load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _make_manifest_project(tmp_path: Path, egv_home: Path, protected: list[str] | None = None) -> Path:
    proj = tmp_path / "demo_project"
    proj.mkdir(parents=True, exist_ok=True)
    egv_dir = proj / ".egv"
    egv_dir.mkdir(exist_ok=True)
    (egv_dir / "manifest.json").write_text(
        json.dumps(
            {
                "egv_home": str(egv_home.resolve()),
                "project_root": str(proj.resolve()),
                "version": "1.30",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (egv_dir / "guard-config.json").write_text(
        json.dumps(
            {
                "protected_subdirs": protected or [],
                "project_type": "greenfield",
                "test": {"command": []},
                "e2e": {"required": False},
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    (proj / "src").mkdir(exist_ok=True)
    return proj


def test_resolve_project_root_finds_manifest_from_subdir_and_rejects_uninitialized(tmp_path: Path):
    guard_core = _load_module("guard_core_t1", SCRIPTS_DIR / "guard_core.py")
    proj = _make_manifest_project(tmp_path, REPO_DIR)
    nested = proj / "src" / "pkg"
    nested.mkdir(parents=True)

    assert guard_core.resolve_project_root(proj) == proj.resolve()
    assert guard_core.resolve_project_root(nested) == proj.resolve()

    orphan = tmp_path / "orphan_dir"
    orphan.mkdir()
    with pytest.raises(FileNotFoundError):
        guard_core.resolve_project_root(orphan)

    # 不能把本机 EGV_HOME 本身误判为业务项目根
    with pytest.raises(FileNotFoundError):
        guard_core.resolve_project_root(REPO_DIR)


def test_guard_config_path_prefers_dot_egv(tmp_path: Path):
    guard_core = _load_module("guard_core_t2", SCRIPTS_DIR / "guard_core.py")
    proj = _make_manifest_project(tmp_path, REPO_DIR, protected=["backend"])

    cfg = guard_core.guard_config_path(proj)
    assert cfg == proj / ".egv" / "guard-config.json"
    assert "backend" in guard_core.load_protected_subdirs(proj)


def test_egv_home_write_blocked_and_dot_egv_allowed(tmp_path: Path):
    guard_core = _load_module("guard_core_t3", SCRIPTS_DIR / "guard_core.py")
    fake_home = tmp_path / "fake_egv_home"
    (fake_home / "org-harness").mkdir(parents=True)
    target_org = fake_home / "org-harness" / "tdd-spec.md"
    target_org.write_text("# tdd\n", encoding="utf-8")

    proj = _make_manifest_project(tmp_path, fake_home, protected=["backend"])
    (proj / "backend").mkdir()

    # 1. 写入 EGV_HOME 绝对路径必须被拦截
    ok, reason = guard_core.evaluate("Write", {"file_path": str(target_org)}, proj)
    assert not ok
    assert "组织包写入拦截" in reason

    # 2. Bash 重定向写入 EGV_HOME 绝对路径必须被拦截
    ok_sh, reason_sh = guard_core.evaluate("Bash", {"command": f'echo hi > "{target_org}"'}, proj)
    assert not ok_sh
    assert "组织包写入拦截" in reason_sh

    # 3. 写入项目自身 .egv/ 放行
    ok_egv, _ = guard_core.evaluate("Edit", {"file_path": str(proj / ".egv" / "project-baseline.md")}, proj)
    assert ok_egv

    # 4. 顶层新建拦截
    ok_top, reason_top = guard_core.evaluate("Bash", {"command": "mkdir __probe__"}, proj)
    assert not ok_top
    assert "顶层写入拦截" in reason_top

    # 5. 受保护子目录新建拦截
    ok_sub, reason_sub = guard_core.evaluate("Write", {"file_path": str(proj / "backend" / "new_mod" / "a.py")}, proj)
    assert not ok_sub
    assert "二级目录写入拦截" in reason_sub


def test_codex_apply_patch_blocked_on_top_level_and_egv_home(tmp_path: Path):
    guard_core = _load_module("guard_core_t4", SCRIPTS_DIR / "guard_core.py")
    fake_home = tmp_path / "fake_egv_home"
    (fake_home / "org-harness").mkdir(parents=True)
    proj = _make_manifest_project(tmp_path, fake_home)

    patch_top = "*** Begin Patch\n*** Add File: illegal_top/foo.py\n+x = 1\n*** End Patch\n"
    ok, reason = guard_core.evaluate("apply_patch", {"input": patch_top}, proj)
    assert not ok
    assert "顶层写入拦截" in reason

    patch_home = f"*** Begin Patch\n*** Update File: {fake_home / 'org-harness' / 'AGENTS.md'}\n+x\n*** End Patch\n"
    ok_h, reason_h = guard_core.evaluate("apply_patch", {"input": patch_home}, proj)
    assert not ok_h
    assert "组织包写入拦截" in reason_h

    patch_ok = "*** Begin Patch\n*** Add File: src/helper.py\n+x = 1\n*** End Patch\n"
    ok_allow, _ = guard_core.evaluate("apply_patch", {"input": patch_ok}, proj)
    assert ok_allow


def test_three_agent_guard_shells_end_to_end(tmp_path: Path):
    proj = _make_manifest_project(tmp_path, REPO_DIR)
    probe = json.dumps({"tool_name": "Bash", "tool_input": {"command": "mkdir __probe__"}}).encode("utf-8")

    # Claude Code 薄壳：exit 2
    r_claude = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "hook-guard-top-level.py")],
        input=probe,
        cwd=str(proj),
        capture_output=True,
    )
    assert r_claude.returncode == 2
    assert "顶层写入拦截" in r_claude.stdout.decode("utf-8", errors="replace")

    # Cursor 薄壳：exit 0 + JSON permission=deny
    cursor_probe = json.dumps({"command": "mkdir __probe__"}).encode("utf-8")
    r_cursor = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "cursor_guard.py")],
        input=cursor_probe,
        cwd=str(proj),
        capture_output=True,
    )
    assert r_cursor.returncode == 0
    cursor_out = json.loads(r_cursor.stdout.decode("utf-8"))
    assert cursor_out["permission"] == "deny"
    assert "顶层写入拦截" in cursor_out["agent_message"]

    # Codex 薄壳：exit 0 + UTF-8 JSON decision=block
    r_codex = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "hook-guard-codex.py")],
        input=probe,
        cwd=str(proj),
        capture_output=True,
    )
    assert r_codex.returncode == 0
    codex_out = json.loads(r_codex.stdout.decode("utf-8"))
    assert codex_out["decision"] == "block"
    assert "顶层写入拦截" in codex_out["reason"]


def test_reminder_hooks_output_dynamic_egv_paths_in_utf8(tmp_path: Path):
    proj = _make_manifest_project(tmp_path, REPO_DIR)
    egv_posix = REPO_DIR.resolve().as_posix()

    # SessionStart 纪律卡
    r_sess = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "hook-session-remind.py")],
        input=b"{}",
        cwd=str(proj),
        capture_output=True,
    )
    assert r_sess.returncode == 0
    sess_data = json.loads(r_sess.stdout.decode("utf-8"))
    ctx = sess_data["additionalContext"]
    assert ".egv/project-baseline.md" in ctx
    assert ".egv/guard-config.json" in ctx
    assert egv_posix in ctx
    assert "docs/egv-std/" not in ctx

    # UserPromptSubmit 症状式触发
    prompt_payload = json.dumps({"prompt": "我装了规则为什么不起作用"}, ensure_ascii=False).encode("utf-8")
    r_intent = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "hook-remind-intent.py")],
        input=prompt_payload,
        cwd=str(proj),
        capture_output=True,
    )
    assert r_intent.returncode == 0
    intent_data = json.loads(r_intent.stdout.decode("utf-8"))
    assert f"{egv_posix}/skills/intent-restore-forensic/SKILL.md" in intent_data["additionalContext"]
    assert "docs/egv-std/" not in intent_data["additionalContext"]
