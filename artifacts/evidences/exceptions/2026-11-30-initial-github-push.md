# 例外申请：首次推送 egv-std 到 GitHub

- 日期：2026-11-30
- 状态：已批准（会话内人工确认）
- 有效期：仅本次首次发布，不可复用

## 违反的意图

- `org-harness/agent-shell.md` #allowlist 仅允许 Git 只读命令（status / diff / log / show / branch）。
- `org-harness/AGENTS.md` primary-agent 权限注明禁止直接 git push。

## 原因

公开空仓库 `https://github.com/zykgithub1/egv-std` 已由维护者创建。本地组织包必须首次提交并推送，安装脚本才能克隆到 `~/.egv-std`。

## 风险

整份工作区变为公开内容。审批前已确认无 `.env` 与密钥文件；`.gitignore` 排除 `__pycache__/` 与 `.pytest_cache/`。

## 审批

维护者在会话中选择「批准，执行这一次初始化、提交并推送」。
