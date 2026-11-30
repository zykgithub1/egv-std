# AGENTS.md | 仓库全局AI编码顶层契约 + AI Agent 角色与能力矩阵（季度评审，非必要不修改，v1.7）
> 变更 2026-10-22：新增第 10 条意图——症状式/模糊输入交互强制遵循 intent-restore-forensic 技能（意图分层还原 → 环境取证 → 分级澄清 → 行动门禁），覆盖 Claude Code / Codex CLI / Cursor 等全部读取根契约的平台；意图正文内嵌口语触发词（不起作用/没生效/报错了/帮我看看为什么）；同步登记：project-baseline.md 映射表触发行、verify-instruction-files.py REQUIRED_FILES、org-onboarding.md #package-layout 与 §5 只读清单。指针新增 skills/intent-restore-forensic/SKILL.md。v1.6→v1.7。
> 变更 2026-10-21：第 9 条意图扩展至 SAD——URS 确认后、PRD 前的架构设计强制使用 doc-std/SAD模版.md（多模块或边界有架构争议项目；单模块小型功能豁免）；意图与动作触发行同步补充自然语言术语（产品需求文档/架构设计说明书/功能设计说明书），提升非缩写表述命中率。指针新增 SAD 模版。v1.5→v1.6。
> 变更 2026-10-09：新增第 8 条 Codex CLI 硬约束执行意图（交付闸口必跑、取证必落位、目录守卫自查、动作必读查表），细则见 agent-adaptation-codex.md。v1.3→v1.4。
> 变更 2026-09-29：合并原 CLAUDE.md（7 条意图）与 AGENTS.md（角色矩阵），统一为单一规范源；部署时双写至项目根 CLAUDE.md 与 AGENTS.md。
> 本文件是组织级 Harness 规则的唯一规范源；项目根 `CLAUDE.md` 与 `AGENTS.md` 均为本文件的运行实例（AI 部署写入，内容一致）。
> 变更频率：按需微调，重大变更同步评审；本文件仅定义意图与角色矩阵，详细子 Agent 行为规则通过指针引用，不嵌入大段细则。

组织意图声明：
1. 所有业务代码变更必须遵循TDD先行，先写失败测试再实现代码，禁止直接提交无测试实现。｜载体指针: ref:./docs/egv-std/org-harness/tdd-spec.md#rules
2. 所有新增文件必须遵守仓库目录结构约定，不得随意新建目录或放置文件。｜载体指针: ref:./docs/egv-std/project-harness/folder-convention.md#structure
3. 所有工具调用与代码变更所涉权限，必须严格遵从角色能力矩阵，严禁越权操作。｜载体指针: ref:./AGENTS.md#capability-matrix
4. 所有代码生成、重构、缺陷修复动作必须输出可审计证据工件，随PR留存。｜载体指针: ref:./docs/egv-std/org-harness/evidence-policy.md#artifact
5. 所有代码变更、校验动作必须遵循本项目基线定义，包含架构边界、工程命令、项目约定与组织规则裁剪范围；动手前先查动作→必读映射表。｜载体指针: ref:./docs/egv-std/project-harness/project-baseline.md#project-baseline-root 与 ref:./docs/egv-std/project-harness/project-baseline.md#action-triggers
6. AI开发全流程必须遵循组织级Harness引擎规则体系，各阶段按规则执行自动化校验。｜载体指针: ref:./docs/egv-std/org-harness/harness-rules.md#harness-binding
7. 违反上述规则的变更，须先提交例外申请并获批。｜载体指针: ref:./docs/egv-std/org-harness/exception-workflow.md#process
8. 在 Codex CLI 环境中，交付收尾前必须执行交付闸口校验并附输出摘要；每次任务收尾必须落位证据工件；无 hook 环境下目录守卫由 Agent 创建目录前自查 guard-config 并提交人工评估。｜载体指针: ref:./docs/egv-std/agent-adaptation-codex.md#codex-hard-rules
9. 所有PRD（产品需求文档）/SAD（架构设计说明书）/FDS（功能设计说明书）的编写与修改必须使用组织统一模版（docs/egv-std/doc-std/），产物须满足模版「写作约定」的编号化、可判定、可追溯要求；SAD仅允许引用已确认版URS作为输入，且单模块系统或小型功能优化可豁免SAD；FDS仅允许引用状态为「已冻结」的PRD作为输入。｜载体指针: ref:./docs/egv-std/doc-std/SAD模版.md#writing-contract 与 ref:./docs/egv-std/doc-std/PRD模版.md#writing-contract 与 ref:./docs/egv-std/doc-std/FDS模版.md#writing-contract
10. 所有「症状式/模糊输入」的交互（如"不起作用""没生效""报错了""帮我看看为什么"，或陈述中含未经证实的环境事实断言如"我已经装了X""以前是正常的"），AI Coding Agent 必须立即阅读并遵循 intent-restore-forensic 技能：先意图分层还原与环境取证，再分级澄清，行动门禁全部满足后才可执行修改性操作。｜载体指针: ref:./docs/egv-std/skills/intent-restore-forensic/SKILL.md

## 角色与能力矩阵 {#agent-matrix}

### Agent角色清单 {#agent-roles}
- primary-agent：主编码Agent（Claude Code主实例），负责需求拆解、代码编写、重构、PR摘要生成
- test-agent：测试子Agent，负责编写测试用例、执行单元测试、校验断言、生成测试报告
- audit-agent：审计取证Agent，负责收集变更证据、风险评估、校验规则合规性
- arch-agent：架构校验Agent，校验目录结构、模块依赖、架构约束，阻止违反目录约定的变更

### 能力权限矩阵 {#capability-matrix}
> 指针：ref:./docs/egv-std/org-harness/agent-capability-rules.md#matrix-rules
| 角色 | 允许工具 | 文件白名单 | 文件黑名单 | 操作限制 |
|---|---|---|---|---|
| primary-agent | read, write, edit, git-status, git-diff | src/, tests/, artifacts/evidences/, docs/ | vendor/, build/, dist/, config/secrets/ | 禁止直接git push；大文件变更必须人工确认 |
| test-agent | read, write, run-test | tests/, src/只读 | secrets, build | 仅可新增/修改测试代码，禁止修改业务核心逻辑 |
| audit-agent | read, stat | 全仓库只读 | 无写权限 | 仅生成取证工件，不能修改源码 |
| arch-agent | read, stat | 全仓库只读 | 无写权限 | 仅校验目录与依赖，禁止写任何文件 |

### Agent通信协议 {#comm-protocol}
> 指针：ref:./docs/egv-std/org-harness/agent-comm.md#protocol
1. 子Agent输出必须结构化：`type: result | warning | violation`，附带证据链接
2. 规则违规时子Agent返回 `violation`，终止任务流转并上报主Agent
3. 所有子Agent输出日志写入 artifacts/evidences/agent-logs/

### Shell工具准入规则 {#shell-rules}
> 指针：ref:./docs/egv-std/org-harness/agent-shell.md#allowlist
允许：测试执行、代码格式化、lint校验；禁止：网络外发、文件删除、权限修改命令。

### 例外权限说明 {#exception-perm}
任何超出矩阵权限的操作，必须走例外审批流程（见"组织意图声明"第 7 条），AI不可自行提升权限。
