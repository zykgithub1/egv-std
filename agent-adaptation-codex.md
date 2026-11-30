# agent-adaptation-codex.md｜Codex CLI 硬约束执行细则（v1.4）
> 变更 2026-10-22：新增 R7 症状式输入自律——意图澄清技能的 Codex 侧兜底；`.codex/hooks.json` 已注册 UserPromptSubmit/SessionStart（待实证，不支持时静默忽略），详见 artifacts/evidences/codex-hook-events-empirical.md。v1.3→v1.4。
> 变更 2026-10-21：补三模式覆盖实证——VS Code 插件（app-server daemon）模式手动验证通过（拦截+放行双场景），守卫覆盖 CLI / VS Code 插件 / Desktop App 三模式（Desktop App 未实测，同引擎同配置家目录推断成立，安装时须引擎 ≥ 0.16x）。v1.2→v1.3。
> 变更 2026-10-21：Codex hooks 已可用（0.16x stable，实证见 artifacts/evidences/codex-hook-payload-evidence.md）——背景节改写；R3 目录守卫改为「hook 机器强制 + 未装/未信任环境自律」双轨口径；新增 R6 hook 信任条款。v1.1→v1.2。
> 变更 2026-10-20：harness-rules v1.5 重编号引用同步（§2.7→§2.8）。v1.0→v1.1。
> 变更 2026-10-09：初版。针对 Codex CLI 无 hooks 机制的现状，将 org-harness 硬约束转为 Agent 必执行条款；由根 AGENTS.md 第 8 条意图引用。
> 载体指针入口：ref:./docs/egv-std/agent-adaptation-codex.md#codex-hard-rules
> 冲突时以根 AGENTS.md 组织意图声明为准；本文件不新增组织意图，仅定义 Codex 侧执行口径。

## 背景 {#background}
Codex CLI 原生读取 AGENTS.md（见 agent-adaptation.md），与 Claude Code 的差异：
- **hooks（0.16x 起）**：支持 PreToolUse 等生命周期 hook（项目级 `.codex/hooks.json`），组织守卫已由 org-onboarding 步骤 4b 落地（`hook-guard-codex.py` + `guard_core.py`）；但 hook 须经逐机信任（`trusted_hash`），**未信任/未安装时静默跳过**——此时以下"自律条款"仍是唯一承载；
- **覆盖模式**：CLI（`codex exec`/交互 TUI）与 VS Code 插件（app-server daemon）已双场景实证（拦截+放行）；Desktop App 与前者共用同一引擎与 `~/.codex/` 配置家目录，机制上同样生效（安装时注意引擎 ≥ 0.16x）。注意 daemon 常驻，**新增/变更信任记录后须重启 VS Code 或 daemon 方能生效**；
- 无插件市场机制，规则生效依赖 AGENTS.md 注入 + hook 机器强制 + Agent 自律执行兜底。

因此 org-harness 的"硬约束"在 Codex 侧按下表转为执行条款：**hook 已装且已信任时由机器强制；否则为 Agent 必执行动作，跳过即违规，按 exception-workflow 之外的处理上报**。

## Codex 硬约束执行条款 {#codex-hard-rules}
| 条款 | 执行方式 | 组织规则来源 |
|---|---|---|
| R1 交付闸口 | 宣布完成/交付前，必须执行 `bash docs/egv-std/scripts/verify-delivery-gate.sh`（或 project-baseline #project-commands 定义的等价命令），并在回复中附输出结论摘要；未执行不得声明完成 | harness-rules §2.8；verification-before-completion |
| R2 取证工件 | 每次代码生成、重构、缺陷修复收尾时，必须将变更说明、校验输出摘要落位 `artifacts/evidences/`（命名 snake_case/kebab-case，禁止中文文件名） | evidence-policy #artifact |
| R3 目录守卫（双轨） | **轨道一（机器强制）**：hook 已装且已信任时，PreToolUse 自动拦截顶层新建、docs/egv-std/ 写入、受保护子目录新建，无需 Agent 判读；**轨道二（自律兜底）**：hook 未装/未信任/被跳过时（如 CI 非交互环境），创建任何新目录前必须读取 `docs/egv-std/project-harness/guard-config.json` 核对 protected_subdirs；顶层目录一律只提交人工评估，不自行创建 | folder-convention #folder-change |
| R4 动作必读 | 动手前按 project-baseline #action-triggers 查表并读取对应必读文件；预期锚点不存在时立即停止并报告人类 | project-baseline #action-triggers |
| R5 指针复述 | 读取必读文件后，用一两句话向用户复述将遵守的关键约束，再动手执行 | project-baseline #action-triggers |
| R6 hook 信任（v1.2 新增） | 会话中发现守卫 hook 未生效（受保护写操作未被拦截）时，必须停止写操作并报告人类完成一次性信任（org-onboarding 步骤 4b），不得在无守卫状态下继续执行受保护写操作 | org-onboarding 步骤 4b |
| R7 症状式输入自律（v1.4 新增） | **轨道一（机器强制，待实证启用）**：Codex 支持 UserPromptSubmit 且 hook 已装已信任时，`hook-remind-intent.py` 自动注入意图澄清提醒；**轨道二（自律兜底）**：事件不支持/未信任/CI 环境时，收到"不起作用/没生效/报错了/帮我看看为什么/我已经装了X"类输入，必须先读 `docs/egv-std/skills/intent-restore-forensic/SKILL.md` 再回应，禁止按字面直接推理 | 根 AGENTS.md 第 10 条意图 |

## 失效处理 {#invalid}
本文件条款与组织级规范冲突时，以组织级规范为准，并按季度评审上报漂移。
