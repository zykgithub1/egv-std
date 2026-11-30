# egv-std

组织级 AI Coding Harness 规则基线与一键接入 CLI。本机一次安装，任意新项目根目录一行 `egv init` 即可同时启用 **Cursor**、**Claude Code**、**Codex CLI** 三端规则与目录守卫。

## 1. 每台电脑安装一次

**Windows (PowerShell)**：
```powershell
irm https://raw.githubusercontent.com/zykgithub1/egv-std/main/install.ps1 | iex
```

**macOS / Linux**：
```bash
curl -fsSL https://raw.githubusercontent.com/zykgithub1/egv-std/main/install.sh | bash
```

安装脚本会自动：
1. 将本仓库克隆至 `~/.egv-std`（Windows 为 `%USERPROFILE%\.egv-std`，可通过 `EGV_HOME` 覆盖）；
2. 将该目录加入用户级 `PATH`，注册全局命令 `egv`；
3. 自动检测本机 `uv` 或 Python 3.10+ 运行时。

## 2. 每个项目根目录运行一次

进入任意**项目根目录**（不要求是 Git 仓库根）：
```bash
egv init
```

按提示回答 7 项项目配置（技术栈、项目类型、测试命令、架构分层、模块 owner、分支策略、受保护子目录）并确认，自动完成：
- 生成本项目独立的 `.egv/`（`project-baseline.md`、`folder-convention.md`、`guard-config.json`、`manifest.json`），各项目互不干扰；
- 生成并合并三端配置：
  - **Cursor**：`.cursor/rules/egv-std.mdc` + `.cursor/hooks.json`
  - **Claude Code**：`.claude/settings.json`
  - **Codex CLI**：`.codex/hooks.json` + 自动写入 `~/.codex/config.toml`（3 事件 `trusted_hash` 与 `[projects]` 信任）
- 生成/追加项目根 `CLAUDE.md`、`AGENTS.md` 及 `.gitignore`（不将本机配置提交到业务仓库）；
- 自动执行三端守卫冒烟验证，失败则自动回滚。

## 3. 日常命令

```bash
# 拉取最新云端规则包（仅更新本机 ~/.egv-std，绝不改动任何项目的 .egv/）
egv upgrade

# 在当前项目根目录运行交付闸口（SI 静态校验 + 项目测试 + 模板同步 + E2E 格式校验）
egv gate

# 已接入项目强制重新配置
egv init --force
```
