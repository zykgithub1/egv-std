# agent-adaptation.md 多 AI Coding Agent 适配矩阵
> 版本：v1.7（2026-10-21）
> 变更 2026-10-21：Codex CLI 新增 PreToolUse hook 承载（项目级 `.codex/hooks.json`，实证见 artifacts/evidences/codex-hook-payload-evidence.md），#l2-equivalents 表与已配置承载节同步更新。v1.6→v1.7。
> 变更 2026-10-20：Cline/Roo 行去除「7 条意图」硬编码表述，改为以 AGENTS.md 为准的条数无关描述（消除意图条数漂移）。v1.5→v1.6。
> 变更 2026-09-29：统一规范源——`org-harness/AGENTS.md` 合并原 CLAUDE.md 7 条意图 + 角色矩阵，成为唯一根契约源；分发映射表同步更新，AGENTS.md 为跨 agent 唯一源头。
> 变更 2026-09-29：#claude-code-l2 同步实际配置（deny 段已移除、降级为可选加固；settings.json 模板入包 docs/egv-std/.claude/）。
> 变更 2026-09-29：迁入组织交付包 docs/egv-std/ 新布局，文件内路径引用同步更新。
> 变更 2026-09-29：补充执行入口说明（org-onboarding.md #onboarding 第 5 步）；无映射内容变更。
> 载体指针：ref:./docs/egv-std/agent-adaptation.md#agent-matrix
> 目的：本仓库规则体系（纯文本 Markdown + ref:#anchor 指针）原则上 agent 无关；本文件定义各 agent 环境下规则文件的**分发映射**与**确定性承载（L2）等价物**。

## 规则文件分发映射 {#agent-matrix}
| Agent | 读取的规则文件 | 分发方式 | 备注 |
|-------|----------------|----------|------|
| Claude Code | `CLAUDE.md`（项目，双写自 AGENTS.md）+ `AGENTS.md`（统一源）+ `~/.claude/CLAUDE.md`（个人区） | 直接放置于仓库根目录 | 本仓库的主适配对象；L2 见下表 |
| Cursor | `.cursor/rules/*.mdc`（项目规则）+ `AGENTS.md`（统一源） | 将 docs/ 细则按需合并/引用进 .cursor/rules；AGENTS.md 内容直接生效 | Cursor 原生读取 AGENTS.md |
| Cline / Roo Code | `.clinerules`（项目）+ `AGENTS.md`（统一源） | 单文件合并模式：将 AGENTS.md 的组织意图清单 + 角色矩阵浓缩进 .clinerules（条数以 AGENTS.md 为准，随版本增长） | 单文件容量有限，细则保留在 docs/ 供 Read |
| OpenAI Codex CLI | `AGENTS.md`（官方约定）+ `.codex/hooks.json`（项目级 L2） | AGENTS.md 直接生效；hooks 由 org-onboarding 步骤 4b 安装 | Codex 原生读取 AGENTS.md；hooks 需逐机信任（见 agent-adaptation-codex.md） |
| 其他（Aider 等） | `--read-conventions` 类参数指定 | 显式传入 docs/egv-std/org-harness/harness-rules.md 等文件 | 依赖启动参数 |

> 分发原则：**AGENTS.md 是组织意图的唯一源头**；向其他 agent 分发时内容从 AGENTS.md + docs/ 派生，禁止各 agent 规则文件独立演化（防漂移）。派生文件由 org-onboarding.md #release 流程随版本发布统一更新。
> 执行入口：本表由 AI 在执行 org-onboarding.md #onboarding 第 5 步（多 agent 分发）时读取；日常开发会话不自动加载。

## L2 确定性承载等价物 {#l2-equivalents}
| 承载层 | Claude Code | Cursor | Cline/Roo | Codex CLI |
|--------|-------------|--------|-----------|-----------|
| 命令拦截（shell 黑名单） | `permissions.deny`（.claude/settings.json） | 无内置 deny；靠 rules 声明 + 人工 | 无内置 deny；靠 rules 声明 + 人工 | 沙箱 approvals 配置 |
| 文件写保护（AGENTS.md/顶层目录） | `permissions.deny` + PreToolUse hook | rules 只能提示（L1） | rules 只能提示（L1） | PreToolUse hook（项目级 `.codex/hooks.json`，v1.7 起；需逐机信任，未信任静默跳过） |
| 流程卡点（测试失败阻断交付） | CI / PreToolUse hook | CI | CI | CI |
| 静态完整性校验（L0） | `scripts/verify-instruction-files.sh`（agent 无关，全平台可跑） | 同左 | 同左 | 同左 |

> 结论：**L0（SI 校验）是跨 agent 唯一普遍可用的承载**；L2 在 Claude Code 最全，Codex CLI 自 v1.7 起具备等价文件写保护承载（依赖逐机信任），其余 agent 当前仅能落到 L1 + CI。CI 层（agent 无关）是多 agent 环境下最优先的统一承载，建议各项目接入（本仓库当前非 git 仓库，CI 待建库后落地）。

## 本仓库已配置的 L2 承载 {#claude-code-l2}
- **Claude Code**：`.claude/settings.json`：PreToolUse hook（`docs/egv-std/scripts/hook-guard-top-level.py` 薄壳 + `guard_core.py` 规则引擎，拦截根目录新建目录/文件、docs/egv-std/ 写入、受保护子目录新建）；配置模板入包 `docs/egv-std/.claude/settings.json`，brownfield 合并且不覆盖的 installation 指引见 org-onboarding.md #onboarding 步骤 4a。
- **Codex CLI**（v1.7 起）：`.codex/hooks.json`：PreToolUse hook（`docs/egv-std/scripts/hook-guard-codex.py` 薄壳，同一 guard_core.py 规则引擎；阻断协议为 exit 0 + JSON decision:block，与 Claude 侧 exit 2 不同，实证见 artifacts/evidences/codex-hook-payload-evidence.md）；配置模板入包 `docs/egv-std/.codex/hooks.json`，installation 与逐机信任指引见 org-onboarding.md #onboarding 步骤 4b。
- `permissions.deny`（删除命令黑名单 + CLAUDE.md/AGENTS.md 写保护）曾为已配置项，**2026-09-29 起移除，降级为可选加固**：恢复时以上表 deny 配置为准，并须走例外审批同步更新本文件。
- 配置变更须走例外审批并同步更新本文件。
