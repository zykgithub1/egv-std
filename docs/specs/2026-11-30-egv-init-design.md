# egv-std 云端分发与 `egv init` 架构设计（v1.1 审定版）

> 日期：2026-11-30
> 状态：已审定并进入实现
> 目标仓库：`d:\projects\egv-std`（独立空白模板仓库，发布至公开仓库 `https://github.com/zykgithub1/egv-std.git`）
> 隔离边界：不修改现有 `d:\projects\M-DOS` 中的任何 `egv-std/` 配置与业务文件

## 1. 背景与目标

1. **每台电脑一行命令安装**：免登录拉取公开仓库到用户固定目录 `~/.egv-std`（Windows 为 `%USERPROFILE%\.egv-std`），自动注册用户级 `PATH`，提供 `egv` 全局命令与 `egv upgrade` 一键更新。
2. **每个项目根目录一行命令接入**：在任意项目根目录（不要求是 Git 仓库根）执行 `egv init`，交互式回答 7 个项目专属问题后，在当前项目根生成 `.egv/` 薄配置，并同时启动 Cursor、Claude Code、Codex 三端规则与目录守卫 hook。
3. **本工作区零侵入**：现有 `d:\projects\M-DOS` 保持原样不动；新仓库在独立的 `d:\projects\egv-std` 目录构建并用于上传 GitHub。

## 2. Python 运行时探测与云端安装

- 默认 `EGV_GIT_URL=https://github.com/zykgithub1/egv-std.git`、`EGV_GIT_BRANCH=main`、`EGV_HOME=~/.egv-std`。
- Python 探测优先级：`uv run --no-project python`（不绑定项目临时 `.venv`）→ 系统级 `python3` / `python`（`>= 3.10`，过滤 WindowsApps 假占位与 `.venv`）。
- Windows 安装：`irm https://raw.githubusercontent.com/zykgithub1/egv-std/main/install.ps1 | iex`
- macOS / Linux 安装：`curl -fsSL https://raw.githubusercontent.com/zykgithub1/egv-std/main/install.sh | bash`
- 日常更新：`egv upgrade`（只更新本机 `EGV_HOME`，绝不修改任何业务项目的 `.egv/`）。

## 3. 项目侧落位与三端适配

- `.egv/`：`project-baseline.md`、`folder-convention.md`、`guard-config.json`、`manifest.json`。
- **Cursor**：`.cursor/rules/egv-std.mdc`（通用 13 行，指向 `EGV_HOME` 与 `.egv/`）+ `.cursor/hooks.json`（`sessionStart` / `beforeSubmitPrompt` / `beforeShellExecution` / `preToolUse`，调用 `cursor_guard.py`）。
- **Claude Code**：`.claude/settings.json`（合并 `PreToolUse` / `UserPromptSubmit` / `SessionStart`，保留 `permissions` 等已有键）。
- **Codex CLI**：`.codex/hooks.json`（`PreToolUse` 含 `Bash|apply_patch`、`UserPromptSubmit`、`SessionStart`）+ 幂等写入 `~/.codex/config.toml`（全部 3 个事件 `trusted_hash` + `[projects.'<project_root>'] trust_level = "trusted"`）。
- **根契约**：greenfield 双写完整 `CLAUDE.md` 与 `AGENTS.md`（指针改写指向 `EGV_HOME` 与 `.egv/`）；brownfield 保留原文在末尾追加；附标记 `<!-- egv-std init -->`。
- **忽略规则与取证目录**：幂等追加 `.egv/`、`.claude/`、`.codex/`、`.cursor/`、`AGENTS.md`、`CLAUDE.md` 至 `.gitignore`，并创建 `artifacts/evidences/.gitkeep`。

## 4. 跨目录脚本改造与回滚

- `guard_core.resolve_project_root(cwd)`：从 `cwd` 向上查找 `.egv/manifest.json`（兼容回退旧 `CLAUDE.md` + `docs/egv-std`/`egv-std`），禁止退化为 `Path(__file__)` 向上查找。
- `guard_core.py`：优先读取 `.egv/guard-config.json`；新增 `EGV_HOME` 绝对路径只读拦截；新增 Codex `apply_patch` 补丁路径校验。
- `hook-remind-intent.py` / `hook-session-remind.py`：动态读取 `.egv/manifest.json` 输出真实路径，强制 UTF-8 字节写 stdout。
- `verify-instruction-files.py` / `verify-delivery-gate.sh` / `egv gate` / `test_templates_sync.py`：manifest 模式下在 `<project_root>` 检查根契约与 `.egv/`，在 `EGV_HOME` 检查组织规范，并对组织规范内 `ref:./docs/egv-std/...` 做前缀重映射。
- `egv init`：写入前备份被改文件（含 `~/.codex/config.toml`），写入后执行 Claude / Cursor / Codex 三通道冒烟自检；任一步失败先还原备份再清理新建文件。
