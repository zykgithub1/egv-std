# -*- coding: utf-8 -*-
"""egv CLI：提供 `egv init`、`egv upgrade`、`egv gate` 与 `egv --version`。"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import egv_agents  # noqa: E402
import guard_core  # noqa: E402

CLI_VERSION = "1.30.0"

REQUIRED_HOME_FILES = (
    "org-harness/AGENTS.md",
    "project-harness/project-baseline.template.md",
    "project-harness/folder-convention.template.md",
    "project-harness/guard-config.template.json",
    ".cursor/rules/egv-std.mdc",
    "scripts/guard_core.py",
    "scripts/cursor_guard.py",
    "scripts/hook-guard-top-level.py",
    "scripts/hook-guard-codex.py",
    "scripts/hook-remind-intent.py",
    "scripts/hook-session-remind.py",
    "scripts/verify-instruction-files.py",
)

GITIGNORE_ENTRIES = (".egv/", ".claude/", ".codex/", ".cursor/", "AGENTS.md", "CLAUDE.md")


def _out(text: str) -> None:
    raw = (text + "\n").encode("utf-8")
    buf = getattr(sys.stdout, "buffer", None)
    if buf is not None:
        buf.write(raw)
        buf.flush()
    else:
        print(text)


def _err(text: str) -> None:
    raw = (text + "\n").encode("utf-8")
    buf = getattr(sys.stderr, "buffer", None)
    if buf is not None:
        buf.write(raw)
        buf.flush()
    else:
        print(text, file=sys.stderr)


def resolve_egv_home() -> Path:
    env_home = os.environ.get("EGV_HOME")
    if env_home:
        return Path(env_home).expanduser().resolve()
    default_home = Path.home() / ".egv-std"
    if default_home.is_dir():
        return default_home.resolve()
    return Path(__file__).resolve().parent.parent


def validate_egv_home(egv_home: Path) -> None:
    if not egv_home.is_dir():
        raise FileNotFoundError(f"本机组织包目录不存在：{egv_home}。请先运行安装命令下载 egv-std。")
    missing = [rel for rel in REQUIRED_HOME_FILES if not (egv_home / rel).is_file()]
    if missing:
        raise FileNotFoundError(f"本机组织包文件不完整（{egv_home}），缺失：{', '.join(missing)}")


def read_pack_version(egv_home: Path) -> str:
    onboarding = egv_home / "org-onboarding.md"
    if onboarding.is_file():
        m = re.search(r"版本：v([0-9.]+)", onboarding.read_text(encoding="utf-8"))
        if m:
            return m.group(1)
    return CLI_VERSION


def _ask_non_empty(prompt: str) -> str:
    while True:
        val = input(prompt).strip()
        if val:
            return val
        _out("输入不能为空，请重新输入。")


def collect_answers_interactive() -> dict[str, str]:
    while True:
        _out("\n请依次填写以下 7 项项目配置（仅保存在当前项目的 .egv/ 目录，不入业务 Git）：")
        tech_stack = _ask_non_empty("1/7 项目技术栈（语言、框架、版本，如 Python 3.12 + FastAPI）: ")
        kind = _ask_non_empty("2/7 项目类型（default / e-commerce / finance / 其他）: ")
        if kind == "其他":
            kind = _ask_non_empty("    请输入具体项目类型名称: ")
        test_cmd = _ask_non_empty("3/7 测试工具链命令（如 uv run pytest / npm test / cargo test）: ")
        arch = _ask_non_empty("4/7 架构分层与核心目录（如 单体：src/api, src/service）: ")
        owners = _ask_non_empty("5/7 模块 owner 映射（如 src/api: 张三；无则填 团队共管）: ")
        branch = _ask_non_empty("6/7 分支策略（GitFlow / Trunk-based）: ")
        protected = _ask_non_empty("7/7 受保护子目录（逗号分隔，如 frontend, backend；不需要填 无）: ")

        answers = {
            "tech_stack": tech_stack,
            "project_kind": kind,
            "test_command": test_cmd,
            "architecture": arch,
            "owners": owners,
            "branch_strategy": branch,
            "protected_subdirs": protected,
        }
        _out("\n--- 配置摘要 ---")
        for k, v in answers.items():
            _out(f"  {k}: {v}")
        confirm = input("确认写入以上配置？[y/N]: ").strip().lower()
        if confirm in ("y", "yes"):
            return answers
        _out("已取消本次输入，重新填写...\n")


def _parse_test_command(cmd_str: str) -> list[str]:
    parts = shlex.split(cmd_str, posix=(os.name != "nt"))
    cleaned = []
    for p in parts:
        if len(p) >= 2 and ((p[0] == '"' and p[-1] == '"') or (p[0] == "'" and p[-1] == "'")):
            p = p[1:-1]
        cleaned.append(p)
    return cleaned


def _parse_protected_subdirs(raw: str) -> list[str]:
    val = raw.strip()
    if not val or val in ("无", "none", "None", "[]"):
        return []
    return [item.strip().strip("/\\") for item in re.split(r"[,，\s]+", val) if item.strip()]


def _is_already_initialized(project_root: Path) -> bool:
    if (project_root / ".egv" / "manifest.json").is_file():
        return True
    for name in ("CLAUDE.md", "AGENTS.md"):
        p = project_root / name
        if p.is_file() and egv_agents.INIT_MARKER in p.read_text(encoding="utf-8", errors="ignore"):
            return True
    return False


class _TxnRecorder:
    """记录本次修改与新建的文件，用于异常或冒烟失败时完整回滚。"""

    def __init__(self) -> None:
        self.backups: dict[Path, bytes] = {}
        self.created_files: list[Path] = []
        self.created_dirs: list[Path] = []

    def ensure_dir(self, path: Path) -> None:
        missing_chain: list[Path] = []
        cur = path
        while not cur.exists():
            missing_chain.append(cur)
            if cur.parent == cur:
                break
            cur = cur.parent
        path.mkdir(parents=True, exist_ok=True)
        for d in reversed(missing_chain):
            if d not in self.created_dirs:
                self.created_dirs.append(d)

    def write_text(self, path: Path, content: str) -> None:
        self.ensure_dir(path.parent)
        if path.exists():
            if path not in self.backups and path not in self.created_files:
                self.backups[path] = path.read_bytes()
        else:
            if path not in self.created_files:
                self.created_files.append(path)
        path.write_text(content, encoding="utf-8")

    def rollback(self) -> None:
        for path, raw in self.backups.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(raw)
        for path in reversed(self.created_files):
            if path.is_file():
                path.unlink(missing_ok=True)
        for d in reversed(self.created_dirs):
            if d.is_dir():
                try:
                    shutil.rmtree(d)
                except OSError:
                    pass


def _render_template(text: str, mapping: dict[str, str]) -> str:
    for k, v in mapping.items():
        text = text.replace(k, v)
    return text


def _merge_gitignore(path: Path) -> str:
    existing = path.read_text(encoding="utf-8") if path.is_file() else ""
    lines = existing.splitlines()
    existing_set = {line.strip() for line in lines}
    added = [e for e in GITIGNORE_ENTRIES if e not in existing_set]
    if not added:
        return existing if existing.endswith("\n") or not existing else existing + "\n"
    base = existing.rstrip("\n")
    sep = "\n" if base else ""
    return base + sep + "\n".join(added) + "\n"


def _merge_contract_file(path: Path, contract_body: str, brownfield: bool) -> str:
    if not brownfield or not path.is_file():
        return contract_body
    old = path.read_text(encoding="utf-8")
    # 覆盖重跑时剥离之前追加的组织契约块，保持原有项目规则完好
    sep_tag = "<!-- 以下为组织规则基线（egv init 追加，勿删除） -->"
    if sep_tag in old:
        old = old.split(sep_tag, 1)[0].rstrip("\n")
    elif egv_agents.INIT_MARKER in old:
        return contract_body
    return f"{old.rstrip()}\n\n{sep_tag}\n\n{contract_body}"


def cmd_init(args: argparse.Namespace) -> int:
    project_root = Path.cwd().resolve()
    egv_home = resolve_egv_home()
    try:
        validate_egv_home(egv_home)
        py_argv, py_cmd_prefix = egv_agents.detect_python_command()
    except Exception as exc:
        _err(f"[egv init 失败] {exc}")
        return 1

    if _is_already_initialized(project_root) and not args.force:
        try:
            reply = input("当前项目已接入 egv-std，是否覆盖重新配置？[y/N]: ").strip().lower()
        except EOFError:
            reply = ""
        if reply not in ("y", "yes"):
            _out("已退出，未修改任何文件。")
            return 0

    if args.answers_json:
        answers = json.loads(Path(args.answers_json).read_text(encoding="utf-8"))
    else:
        answers = collect_answers_interactive()

    brownfield = any(
        (project_root / n).is_file()
        and egv_agents.INIT_MARKER not in (project_root / n).read_text(encoding="utf-8", errors="ignore")
        for n in ("CLAUDE.md", "AGENTS.md")
    )
    protected_list = _parse_protected_subdirs(str(answers.get("protected_subdirs", "")))
    egv_posix = egv_home.resolve().as_posix()
    mapping = {
        "{{EGV_HOME}}": egv_posix,
        "{{TECH_STACK}}": str(answers["tech_stack"]),
        "{{PROJECT_KIND}}": str(answers["project_kind"]),
        "{{TEST_COMMAND}}": str(answers["test_command"]),
        "{{ARCHITECTURE}}": str(answers["architecture"]),
        "{{OWNERS}}": str(answers["owners"]),
        "{{BRANCH_STRATEGY}}": str(answers["branch_strategy"]),
        "{{PROTECTED_SUBDIRS}}": ", ".join(protected_list) if protected_list else "无（仅启用顶层拦截）",
    }

    txn = _TxnRecorder()
    try:
        egv_dir = project_root / ".egv"
        baseline_tpl = (egv_home / "project-harness" / "project-baseline.template.md").read_text(encoding="utf-8")
        folder_tpl = (egv_home / "project-harness" / "folder-convention.template.md").read_text(encoding="utf-8")
        guard_tpl = json.loads((egv_home / "project-harness" / "guard-config.template.json").read_text(encoding="utf-8"))
        mdc_tpl = (egv_home / ".cursor" / "rules" / "egv-std.mdc").read_text(encoding="utf-8")

        guard_tpl["protected_subdirs"] = protected_list
        guard_tpl["project_type"] = "brownfield" if brownfield else "greenfield"
        guard_tpl.setdefault("test", {})["command"] = _parse_test_command(str(answers["test_command"]))

        manifest = {
            "egv_home": str(egv_home.resolve()),
            "project_root": str(project_root),
            "version": read_pack_version(egv_home),
            "initialized_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }

        txn.write_text(egv_dir / "project-baseline.md", _render_template(baseline_tpl, mapping))
        txn.write_text(egv_dir / "folder-convention.md", _render_template(folder_tpl, mapping))
        txn.write_text(egv_dir / "guard-config.json", json.dumps(guard_tpl, ensure_ascii=False, indent=2) + "\n")
        txn.write_text(egv_dir / "manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

        # Cursor
        txn.write_text(project_root / ".cursor" / "rules" / "egv-std.mdc", _render_template(mdc_tpl, mapping))
        cursor_hooks_path = project_root / ".cursor" / "hooks.json"
        cursor_hooks = egv_agents.build_cursor_hooks(cursor_hooks_path, py_cmd_prefix, egv_home)
        txn.write_text(cursor_hooks_path, json.dumps(cursor_hooks, ensure_ascii=False, indent=2) + "\n")

        # Claude Code
        claude_path = project_root / ".claude" / "settings.json"
        claude_cfg = egv_agents.build_claude_settings(claude_path, py_cmd_prefix, egv_home)
        txn.write_text(claude_path, json.dumps(claude_cfg, ensure_ascii=False, indent=2) + "\n")

        # Codex CLI + config.toml 信任
        codex_hooks_path = project_root / ".codex" / "hooks.json"
        codex_hooks = egv_agents.build_codex_hooks(codex_hooks_path, py_cmd_prefix, egv_home)
        txn.write_text(codex_hooks_path, json.dumps(codex_hooks, ensure_ascii=False, indent=2) + "\n")

        codex_home = Path(os.environ.get("CODEX_HOME") or (Path.home() / ".codex")).expanduser()
        codex_cfg_path = codex_home / "config.toml"
        new_toml = egv_agents.update_codex_config_toml(codex_cfg_path, codex_hooks_path, codex_hooks, project_root)
        txn.write_text(codex_cfg_path, new_toml)

        # 根契约 CLAUDE.md / AGENTS.md
        contract = egv_agents.render_root_contract(egv_home)
        for name in ("CLAUDE.md", "AGENTS.md"):
            target = project_root / name
            txn.write_text(target, _merge_contract_file(target, contract, brownfield))

        # 取证目录与 .gitignore
        gitkeep = project_root / "artifacts" / "evidences" / ".gitkeep"
        if not gitkeep.exists():
            txn.write_text(gitkeep, "")
        txn.write_text(project_root / ".gitignore", _merge_gitignore(project_root / ".gitignore"))

        # 三通道冒烟自检
        egv_agents.run_three_channel_smoke(py_argv, egv_home, project_root)
    except Exception as exc:
        _err(f"[egv init 失败] {exc}，正在回滚本次变更...")
        txn.rollback()
        return 1

    _out(f"egv-std 接入完成！项目根：{project_root}")
    _out("已启用通道：Cursor（.cursor/rules + hooks.json）、Claude Code（.claude/settings.json）、Codex CLI（.codex/hooks.json + 信任）")
    _out("提示：如使用 Codex VS Code 插件或 Desktop App，请重启一次以刷新 hook 信任缓存。")
    return 0


def cmd_upgrade(_args: argparse.Namespace) -> int:
    egv_home = resolve_egv_home()
    if not (egv_home / ".git").exists():
        _err(f"[egv upgrade 失败] {egv_home} 不是 Git 仓库，无法自动拉取更新。")
        return 1
    r = subprocess.run(["git", "-C", str(egv_home), "pull", "--ff-only"], capture_output=True)
    if r.returncode != 0:
        _err(r.stderr.decode("utf-8", errors="replace").strip() or "git pull 失败")
        return r.returncode
    _out(r.stdout.decode("utf-8", errors="replace").strip() or "egv-std 已是最新版本。")
    return 0


def cmd_gate(_args: argparse.Namespace) -> int:
    try:
        root = guard_core.resolve_project_root(Path.cwd())
        egv_home = guard_core.load_egv_home(root) or resolve_egv_home()
        py_argv, _ = egv_agents.detect_python_command()
    except Exception as exc:
        _err(f"[egv gate 失败] {exc}")
        return 1

    cfg_path = guard_core.guard_config_path(root)
    cfg = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.is_file() else {}
    failed = False

    _out("\n==> 1/3 SI 校验（verify-instruction-files）")
    si_env = dict(os.environ)
    if cfg.get("project_type") == "brownfield":
        si_env["EGV_SI_BROWNFIELD"] = "1"
    r_si = subprocess.run([*py_argv, str(egv_home / "scripts" / "verify-instruction-files.py")], cwd=str(root), env=si_env)
    if r_si.returncode != 0:
        failed = True

    _out("\n==> 2/3 项目测试与模板同步检查")
    test_cmd = (cfg.get("test") or {}).get("command") or []
    test_env = dict(os.environ)
    test_env["EGV_GATE_INNER"] = "1"
    if test_cmd:
        r_test = subprocess.run(test_cmd, cwd=str(root), env=test_env)
    else:
        r_test = subprocess.run([*py_argv, "-m", "pytest", "tests/", "-q"], cwd=str(root), env=test_env)
    if r_test.returncode != 0:
        failed = True

    sync_script = egv_home / "org-harness" / "templates-test" / "sync-test" / "test_templates_sync.py"
    if sync_script.is_file():
        r_sync = subprocess.run([*py_argv, str(sync_script)], cwd=str(root))
        if r_sync.returncode != 0:
            failed = True

    _out("\n==> 3/3 E2E 用例格式校验")
    e2e_dir = root / "tests" / "e2e"
    e2e_req = bool((cfg.get("e2e") or {}).get("required", False))
    if not e2e_dir.is_dir():
        if e2e_req:
            _err("ERROR: e2e.required=true 但 tests/e2e/ 不存在")
            failed = True
        else:
            _out("WARN: tests/e2e/ 尚未懒落位，跳过 E2E 用例格式校验")
    else:
        r_e2e = subprocess.run([*py_argv, str(egv_home / "scripts" / "validate_e2e_cases.py"), "tests/e2e"], cwd=str(root))
        if r_e2e.returncode != 0:
            failed = True

    if failed:
        _err("\n交付闸口：存在失败项，按 §2.8 不得进入 delivery")
        return 1
    _out("\n交付闸口：全部通过")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="egv", description="egv-std 组织规范 CLI")
    parser.add_argument("--version", action="version", version=f"egv {CLI_VERSION}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="在当前项目根目录初始化 .egv 配置与三端规则/守卫")
    p_init.add_argument("--force", action="store_true", help="已接入项目直接覆盖重新配置")
    p_init.add_argument("--answers-json", dest="answers_json", help="非交互 JSON 答案文件（自动化测试用）")
    p_init.set_defaults(func=cmd_init)

    p_up = sub.add_parser("upgrade", help="从云端拉取最新本机组织包（不影响各项目 .egv/）")
    p_up.set_defaults(func=cmd_upgrade)

    p_gate = sub.add_parser("gate", help="在当前项目运行交付闸口（SI 校验 + 测试 + E2E）")
    p_gate.set_defaults(func=cmd_gate)

    ns = parser.parse_args(argv)
    return ns.func(ns)


if __name__ == "__main__":
    sys.exit(main())
