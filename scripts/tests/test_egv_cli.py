# -*- coding: utf-8 -*-
"""egv CLI（init / upgrade / gate / --version）与三端配置生成单元测试。"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = SCRIPTS_DIR.parent
EGV_PY = SCRIPTS_DIR / "egv.py"


def _run_egv(
    args: list[str],
    cwd: Path,
    egv_home: Path | None = None,
    codex_home: Path | None = None,
    stdin_text: str = "",
    extra_env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    if egv_home is not None:
        env["EGV_HOME"] = str(egv_home)
    if codex_home is not None:
        env["CODEX_HOME"] = str(codex_home)
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, str(EGV_PY), *args],
        cwd=str(cwd),
        input=stdin_text.encode("utf-8"),
        env=env,
        capture_output=True,
    )


def _write_answers(path: Path, overrides: dict | None = None) -> Path:
    data = {
        "tech_stack": "Python 3.12 + FastAPI",
        "project_kind": "default",
        "test_command": f'"{sys.executable}" -c "assert 1 == 1"',
        "architecture": "单体分层：app/api, app/service, app/repo",
        "owners": "app/api: Alice; app/service: Bob",
        "branch_strategy": "Trunk-based",
        "protected_subdirs": "app, infra",
    }
    if overrides:
        data.update(overrides)
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return path


def _file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_init_fails_when_egv_home_missing_or_incomplete(tmp_path: Path):
    proj = tmp_path / "p_missing"
    proj.mkdir()
    ans = _write_answers(tmp_path / "ans.json")
    codex_home = tmp_path / "codex"

    r = _run_egv(["init", "--answers-json", str(ans)], cwd=proj, egv_home=tmp_path / "nonexistent", codex_home=codex_home)
    assert r.returncode != 0
    assert not (proj / ".egv").exists()


def test_init_greenfield_non_git_project_full_artifacts_and_si_pass(tmp_path: Path):
    proj = tmp_path / "plain_dir_project"
    proj.mkdir()
    ans = _write_answers(tmp_path / "ans.json")
    codex_home = tmp_path / "codex_home"

    r = _run_egv(["init", "--answers-json", str(ans)], cwd=proj, egv_home=REPO_DIR, codex_home=codex_home)
    out = r.stdout.decode("utf-8", errors="replace")
    err = r.stderr.decode("utf-8", errors="replace")
    assert r.returncode == 0, f"STDOUT:\n{out}\nSTDERR:\n{err}"

    # 1. .egv/ 四件套与 manifest
    manifest = json.loads((proj / ".egv" / "manifest.json").read_text(encoding="utf-8"))
    assert Path(manifest["project_root"]).resolve() == proj.resolve()
    assert Path(manifest["egv_home"]).resolve() == REPO_DIR.resolve()

    guard_cfg = json.loads((proj / ".egv" / "guard-config.json").read_text(encoding="utf-8"))
    assert guard_cfg["project_type"] == "greenfield"
    assert guard_cfg["protected_subdirs"] == ["app", "infra"]
    assert guard_cfg["test"]["command"] == [sys.executable, "-c", "assert 1 == 1"]

    # 2. 模板无残留、无 M-DOS 字样、无 docs/egv-std/ 失效引用
    for rel in (".egv/project-baseline.md", ".egv/folder-convention.md", ".cursor/rules/egv-std.mdc"):
        text = (proj / rel).read_text(encoding="utf-8")
        assert "{{" not in text, f"{rel} 存在未替换槽位"
        assert "M-DOS" not in text, f"{rel} 残留 M-DOS"
        assert "m-dos-backend" not in text, f"{rel} 残留 m-dos-backend"
        assert "docs/egv-std/" not in text, f"{rel} 残留 docs/egv-std/"

    # 3. 三端配置全部生成且指向本机包
    cursor_hooks = json.loads((proj / ".cursor" / "hooks.json").read_text(encoding="utf-8"))
    assert "beforeShellExecution" in cursor_hooks["hooks"]
    assert "preToolUse" in cursor_hooks["hooks"]
    assert "cursor_guard.py" in cursor_hooks["hooks"]["preToolUse"][0]["command"]

    claude_cfg = json.loads((proj / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert "PreToolUse" in claude_cfg["hooks"]
    assert "hook-guard-top-level.py" in claude_cfg["hooks"]["PreToolUse"][0]["hooks"][0]["command"]

    codex_hooks = json.loads((proj / ".codex" / "hooks.json").read_text(encoding="utf-8"))
    assert "PreToolUse" in codex_hooks["hooks"]
    assert "UserPromptSubmit" in codex_hooks["hooks"]
    assert "SessionStart" in codex_hooks["hooks"]

    # 4. Codex config.toml 写入 3 个事件 trusted_hash 与 [projects] 信任
    toml_text = (codex_home / "config.toml").read_text(encoding="utf-8")
    assert ":pre_tool_use:0:0']" in toml_text
    assert ":user_prompt_submit:0:0']" in toml_text
    assert ":session_start:0:0']" in toml_text
    assert f"[projects.'{proj.resolve()}']" in toml_text
    assert 'trust_level = "trusted"' in toml_text

    # 5. .gitignore 与取证目录
    gi = (proj / ".gitignore").read_text(encoding="utf-8").splitlines()
    for entry in (".egv/", ".claude/", ".codex/", ".cursor/", "AGENTS.md", "CLAUDE.md"):
        assert entry in gi
    assert (proj / "artifacts" / "evidences" / ".gitkeep").is_file()

    # 6. SI 静态校验 0 失败
    r_si = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "verify-instruction-files.py")],
        cwd=str(proj),
        capture_output=True,
    )
    assert r_si.returncode == 0, r_si.stdout.decode("utf-8", errors="replace")

    # 7. egv gate 整条链路通过
    r_gate = _run_egv(["gate"], cwd=proj, egv_home=REPO_DIR, codex_home=codex_home)
    gate_out = r_gate.stdout.decode("utf-8", errors="replace")
    assert r_gate.returncode == 0, gate_out + r_gate.stderr.decode("utf-8", errors="replace")
    assert "交付闸口：全部通过" in gate_out


def test_two_projects_get_isolated_baselines_and_templates_unchanged(tmp_path: Path):
    tpl_baseline = REPO_DIR / "project-harness" / "project-baseline.template.md"
    tpl_folder = REPO_DIR / "project-harness" / "folder-convention.template.md"
    h1_before = _file_sha256(tpl_baseline)
    h2_before = _file_sha256(tpl_folder)

    p1 = tmp_path / "proj_alpha"
    p2 = tmp_path / "proj_beta"
    p1.mkdir()
    p2.mkdir()
    codex_home = tmp_path / "codex"

    a1 = _write_answers(tmp_path / "a1.json", {"tech_stack": "Go 1.23 + Gin", "test_command": "go test ./...", "protected_subdirs": "无"})
    a2 = _write_answers(tmp_path / "a2.json", {"tech_stack": "Rust 1.80 + Axum", "test_command": "cargo test", "protected_subdirs": "crates"})

    assert _run_egv(["init", "--answers-json", str(a1)], cwd=p1, egv_home=REPO_DIR, codex_home=codex_home).returncode == 0
    assert _run_egv(["init", "--answers-json", str(a2)], cwd=p2, egv_home=REPO_DIR, codex_home=codex_home).returncode == 0

    b1 = (p1 / ".egv" / "project-baseline.md").read_text(encoding="utf-8")
    b2 = (p2 / ".egv" / "project-baseline.md").read_text(encoding="utf-8")
    assert "Go 1.23 + Gin" in b1 and "Rust 1.80 + Axum" not in b1
    assert "Rust 1.80 + Axum" in b2 and "Go 1.23 + Gin" not in b2
    assert json.loads((p1 / ".egv" / "guard-config.json").read_text(encoding="utf-8"))["protected_subdirs"] == []
    assert json.loads((p2 / ".egv" / "guard-config.json").read_text(encoding="utf-8"))["protected_subdirs"] == ["crates"]

    # 本机模板字节不变
    assert _file_sha256(tpl_baseline) == h1_before
    assert _file_sha256(tpl_folder) == h2_before


def test_brownfield_preserves_existing_configs_and_reentry_safe_exit(tmp_path: Path):
    proj = tmp_path / "bf_proj"
    proj.mkdir()
    (proj / "CLAUDE.md").write_text("# My Existing Project Rules\nKeep me intact.\n", encoding="utf-8")
    (proj / ".claude").mkdir()
    (proj / ".claude" / "settings.json").write_text(
        json.dumps({"permissions": {"allow": ["Read"]}, "hooks": {}}, ensure_ascii=False),
        encoding="utf-8",
    )
    codex_home = tmp_path / "codex"
    codex_home.mkdir()
    (codex_home / "config.toml").write_text(
        'model = "gpt-5"\n\n[mcp_servers.custom]\ncommand = "demo"\n',
        encoding="utf-8",
    )

    ans = _write_answers(tmp_path / "ans.json")
    r = _run_egv(["init", "--answers-json", str(ans)], cwd=proj, egv_home=REPO_DIR, codex_home=codex_home)
    assert r.returncode == 0, r.stderr.decode("utf-8", errors="replace")

    claude_md = (proj / "CLAUDE.md").read_text(encoding="utf-8")
    assert claude_md.startswith("# My Existing Project Rules\nKeep me intact.\n")
    assert "<!-- egv-std init -->" in claude_md
    assert json.loads((proj / ".egv" / "guard-config.json").read_text(encoding="utf-8"))["project_type"] == "brownfield"

    settings = json.loads((proj / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert settings["permissions"] == {"allow": ["Read"]}

    toml_after = (codex_home / "config.toml").read_text(encoding="utf-8")
    assert '[mcp_servers.custom]' in toml_after

    # 重入：空输入应以 exit 0 退出且不改动文件
    baseline_before = (proj / ".egv" / "project-baseline.md").read_text(encoding="utf-8")
    ans2 = _write_answers(tmp_path / "ans2.json", {"tech_stack": "Should Not Apply"})
    r_skip = _run_egv(["init", "--answers-json", str(ans2)], cwd=proj, egv_home=REPO_DIR, codex_home=codex_home, stdin_text="\n")
    assert r_skip.returncode == 0
    assert (proj / ".egv" / "project-baseline.md").read_text(encoding="utf-8") == baseline_before

    # --force 覆盖重跑：幂等无重复段
    r_force = _run_egv(["init", "--force", "--answers-json", str(ans2)], cwd=proj, egv_home=REPO_DIR, codex_home=codex_home)
    assert r_force.returncode == 0
    assert "Should Not Apply" in (proj / ".egv" / "project-baseline.md").read_text(encoding="utf-8")
    toml_re = (codex_home / "config.toml").read_text(encoding="utf-8")
    assert toml_re.count(":pre_tool_use:0:0']") == 1
    assert toml_re.count(f"[projects.'{proj.resolve()}']") == 1


def test_smoke_failure_rolls_back_all_changes(tmp_path: Path):
    proj = tmp_path / "rollback_proj"
    proj.mkdir()
    orig_claude = "# Original CLAUDE\n"
    (proj / "CLAUDE.md").write_text(orig_claude, encoding="utf-8")
    codex_home = tmp_path / "codex"
    codex_home.mkdir()
    orig_toml = 'model = "keep-me"\n'
    (codex_home / "config.toml").write_text(orig_toml, encoding="utf-8")

    ans = _write_answers(tmp_path / "ans.json")
    r = _run_egv(
        ["init", "--answers-json", str(ans)],
        cwd=proj,
        egv_home=REPO_DIR,
        codex_home=codex_home,
        extra_env={"EGV_FORCE_SMOKE_FAIL": "1"},
    )
    assert r.returncode != 0
    assert (proj / "CLAUDE.md").read_text(encoding="utf-8") == orig_claude
    assert (codex_home / "config.toml").read_text(encoding="utf-8") == orig_toml
    assert not (proj / ".egv").exists()
    assert not (proj / ".cursor").exists()


def test_upgrade_pulls_remote_without_touching_project_dot_egv(tmp_path: Path):
    bare = tmp_path / "remote.git"
    work = tmp_path / "upstream"
    egv_home = tmp_path / "local_egv_home"
    subprocess.run(["git", "init", "--bare", str(bare)], check=True, capture_output=True)
    subprocess.run(["git", "clone", str(bare), str(work)], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(work), "config", "user.email", "test@example.com"], check=True)
    subprocess.run(["git", "-C", str(work), "config", "user.name", "Test"], check=True)
    (work / "VERSION.txt").write_text("1.0\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(work), "add", "."], check=True)
    subprocess.run(["git", "-C", str(work), "commit", "-m", "init"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(work), "push", "origin", "HEAD"], check=True, capture_output=True)

    subprocess.run(["git", "clone", str(bare), str(egv_home)], check=True, capture_output=True)
    # 远端推送新提交
    (work / "VERSION.txt").write_text("2.0\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(work), "add", "."], check=True)
    subprocess.run(["git", "-C", str(work), "commit", "-m", "v2"], check=True, capture_output=True)
    subprocess.run(["git", "-C", str(work), "push", "origin", "HEAD"], check=True, capture_output=True)

    # 外部业务项目已有 .egv/project-baseline.md
    proj = tmp_path / "biz_proj"
    (proj / ".egv").mkdir(parents=True)
    (proj / ".egv" / "project-baseline.md").write_text("custom-biz-baseline", encoding="utf-8")

    r = _run_egv(["upgrade"], cwd=proj, egv_home=egv_home)
    assert r.returncode == 0, r.stderr.decode("utf-8", errors="replace")
    assert (egv_home / "VERSION.txt").read_text(encoding="utf-8").strip() == "2.0"
    assert (proj / ".egv" / "project-baseline.md").read_text(encoding="utf-8") == "custom-biz-baseline"


def test_egv_wrapper_entrypoint_end_to_end(tmp_path: Path):
    proj = tmp_path / "wrapper_proj"
    proj.mkdir()
    codex_home = tmp_path / "codex"
    codex_home.mkdir()
    ans = _write_answers(tmp_path / "ans.json")

    env = os.environ.copy()
    env["EGV_HOME"] = str(REPO_DIR)
    env["CODEX_HOME"] = str(codex_home)
    wrapper = [str(REPO_DIR / "egv.cmd")] if os.name == "nt" else [str(REPO_DIR / "egv")]

    r_ver = subprocess.run(wrapper + ["--version"], cwd=str(proj), env=env, capture_output=True)
    assert r_ver.returncode == 0, r_ver.stderr.decode("utf-8", errors="replace")
    assert "egv" in r_ver.stdout.decode("utf-8", errors="replace")

    r_init = subprocess.run(wrapper + ["init", "--answers-json", str(ans)], cwd=str(proj), env=env, capture_output=True)
    assert r_init.returncode == 0, r_init.stderr.decode("utf-8", errors="replace")

    r_gate = subprocess.run(wrapper + ["gate"], cwd=str(proj), env=env, capture_output=True)
    assert r_gate.returncode == 0, r_gate.stderr.decode("utf-8", errors="replace")


def test_package_hook_configs_resolve_from_repo_root():
    """本仓库根即规则包，hook 命令不能再带 docs/egv-std 前缀。"""
    for rel in (".claude/settings.json", ".codex/hooks.json"):
        text = (REPO_DIR / rel).read_text(encoding="utf-8")
        assert "docs/egv-std/scripts/" not in text, rel
        assert "scripts/hook-remind-intent.py" in text, rel
        assert "scripts/hook-session-remind.py" in text, rel


def test_install_scripts_syntax_and_repo_url():
    ps1 = REPO_DIR / "install.ps1"
    sh = REPO_DIR / "install.sh"
    assert "zykgithub1/egv-std.git" in ps1.read_text(encoding="utf-8")
    assert "zykgithub1/egv-std.git" in sh.read_text(encoding="utf-8")
    if os.name == "nt":
        cmd = [
            "powershell",
            "-NoProfile",
            "-Command",
            f"$errors = $null; [void][System.Management.Automation.Language.Parser]::ParseFile('{ps1}', [ref]$null, [ref]$errors); if ($errors.Count -gt 0) {{ $errors | Write-Error; exit 1 }}",
        ]
        r = subprocess.run(cmd, capture_output=True)
        assert r.returncode == 0, r.stderr.decode("utf-8", errors="replace")

