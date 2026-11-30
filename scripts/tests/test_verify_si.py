# -*- coding: utf-8 -*-
"""verify-instruction-files.py 在 .egv/manifest.json 跨目录模式下的单元测试。"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1]
REPO_DIR = SCRIPTS_DIR.parent


def _prepare_initialized_project(tmp_path: Path, brownfield: bool = False) -> Path:
    proj = tmp_path / ("bf_proj" if brownfield else "gf_proj")
    (proj / ".egv").mkdir(parents=True)
    (proj / "artifacts" / "evidences").mkdir(parents=True)

    egv_posix = REPO_DIR.resolve().as_posix()
    (proj / ".egv" / "manifest.json").write_text(
        json.dumps(
            {
                "egv_home": str(REPO_DIR.resolve()),
                "project_root": str(proj.resolve()),
                "version": "1.30",
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    baseline = (REPO_DIR / "project-harness" / "project-baseline.template.md").read_text(encoding="utf-8")
    folder_conv = (REPO_DIR / "project-harness" / "folder-convention.template.md").read_text(encoding="utf-8")
    replacements = {
        "{{EGV_HOME}}": egv_posix,
        "{{TECH_STACK}}": "Python 3.12 + FastAPI",
        "{{PROJECT_KIND}}": "default",
        "{{TEST_COMMAND}}": "pytest -q",
        "{{ARCHITECTURE}}": "src/api, src/service",
        "{{OWNERS}}": "team-a",
        "{{BRANCH_STRATEGY}}": "Trunk-based",
        "{{PROTECTED_SUBDIRS}}": "无",
    }
    for k, v in replacements.items():
        baseline = baseline.replace(k, v)
        folder_conv = folder_conv.replace(k, v)
    (proj / ".egv" / "project-baseline.md").write_text(baseline, encoding="utf-8")
    (proj / ".egv" / "folder-convention.md").write_text(folder_conv, encoding="utf-8")

    agents_src = (REPO_DIR / "org-harness" / "AGENTS.md").read_text(encoding="utf-8")
    rewritten = agents_src.replace(
        "ref:./docs/egv-std/project-harness/", "ref:./.egv/"
    ).replace(
        "ref:./docs/egv-std/", f"ref:{egv_posix}/"
    )
    if brownfield:
        (proj / "CLAUDE.md").write_text("# Old Project Rules\n\n" + rewritten, encoding="utf-8")
        (proj / "AGENTS.md").write_text("# Old Agent\n\n1. extra rule\n\n" + rewritten, encoding="utf-8")
    else:
        (proj / "CLAUDE.md").write_text(rewritten, encoding="utf-8")
        (proj / "AGENTS.md").write_text(rewritten, encoding="utf-8")
    return proj


def test_verify_instruction_files_passes_in_manifest_mode(tmp_path: Path):
    proj = _prepare_initialized_project(tmp_path, brownfield=False)
    r = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "verify-instruction-files.py")],
        cwd=str(proj),
        capture_output=True,
    )
    out = r.stdout.decode("utf-8", errors="replace")
    err = r.stderr.decode("utf-8", errors="replace")
    assert r.returncode == 0, f"STDOUT:\n{out}\nSTDERR:\n{err}"
    assert "失败 0 项" in out


def test_verify_instruction_files_brownfield_downgrades_si03(tmp_path: Path):
    proj = _prepare_initialized_project(tmp_path, brownfield=True)
    # 人为破坏两个文件意图条数不一致（CLAUDE.md 少一条）
    (proj / "CLAUDE.md").write_text(
        (proj / "CLAUDE.md").read_text(encoding="utf-8").replace("10. 所有", "- 所有"),
        encoding="utf-8",
    )
    env = dict(os.environ)
    env["EGV_SI_BROWNFIELD"] = "1"
    r = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "verify-instruction-files.py")],
        cwd=str(proj),
        env=env,
        capture_output=True,
    )
    out = r.stdout.decode("utf-8", errors="replace")
    assert r.returncode == 0, out
    assert "WARN" in out
