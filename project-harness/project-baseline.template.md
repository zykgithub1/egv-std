# project-baseline.md｜项目专属基线文档（v1.17）
> 变更 2026-11-30：转为云端分发通用模板（`egv init` 渲染），组织规范路径指向本机包 `{{EGV_HOME}}`，项目专属配置落位于 `.egv/`。v1.16→v1.17。
> 变更 2026-10-22：#action-triggers 新增「症状式提问、模糊报障、环境断言求证」触发行，指向 skills/intent-restore-forensic/SKILL.md（配合 AGENTS.md v1.7 第 10 条意图）。v1.13→v1.14。
> 变更 2026-10-21：#action-triggers 新增「编写/修改 SAD」触发行；doc-std 三行触发动作列扩展自然语言同义词（架构设计 / 产品需求文档 / 功能设计说明书等），提升非缩写表述的命中率（配合 AGENTS.md v1.6 第 9 条意图扩展）。v1.12→v1.13。
> 变更 2026-10-20：#guard-config 新增 project_type 与 e2e.required 说明；coverage 新增 required/report_file 语义；首次接入以 guard-config.template.json 为起点生成实例。v1.11→v1.12。
> 变更 2026-10-20：harness-rules v1.5 重编号引用同步（§2.7→§2.8、§2.5→§2.6、§2.3/§2.4→§2.4/§2.5）；FDS 触发行上游关卡指向 §2.2 设计阶段。v1.10→v1.11。
> 变更 2026-10-20：#action-triggers 新增「编写/修改 PRD」「编写/修改 FDS」两个触发行，分别指向 doc-std/PRD模版.md 与 doc-std/FDS模版.md（配合 AGENTS.md v1.5 第 9 条意图）。v1.9→v1.10。
> 变更 2026-10-14：#action-triggers 新增"编辑富文本文档/Edit 匹配失败排查 Unicode"触发行，指向 agent-shell.md #unicode-normalize。v1.8→v1.9。
> 变更 2026-09-30：#guard-config 新增自定义测试命令配置说明（test.command 键），非 pytest 项目可覆盖闸口默认测试命令。v1.7→v1.8。
> 变更 2026-09-30：#project-commands 新增交付闸口命令；#guard-config 新增覆盖率门槛配置说明（coverage 键）。v1.6→v1.7。
> 变更 2026-09-29：#action-triggers 新增"创建、修改 Skill/Tool"触发行，指向 skill-spec/。v1.5→v1.6。
> 变更 2026-09-29：#project-conventions 新增"合并评审约定"小节，定义项目级合并评审标准的落位与引用。v1.4→v1.5。
> 变更 2026-09-29：新增 #guard-config 目录守卫配置小节，定义受保护子目录列表及 guard-config.json 配置规范。
> 载体指针入口：ref:./.egv/project-baseline.md#project-baseline-root
> 本文件定义当前项目独有信息；组织通用规则见本机包 `{{EGV_HOME}}/org-harness/`；冲突时以 CLAUDE.md / AGENTS.md 组织意图为准。

## 项目基线总入口 {#project-baseline-root}
所有AI编码任务执行前，按需读取本文件内对应小节。
本文件仅描述本项目定制基线，不重写组织级规则。

## ⓪ 动作→必读文件触发映射 {#action-triggers}
> 用途：把"该读哪份细则"从模型自行场景推理降为查表。收到任何任务先按本表第一列匹配动作类型，**动手前必读**对应文件；表中"预期锚点"在目标文件内不存在时，按指针失效处理（立即停止并报告人类）。
> 动作命中多行时，每行对应的文件都必须读。

| 拟执行的动作 | 动手前必读文件 | 预期锚点 |
|---|---|---|
| 新建、修改业务源码、scripts/、tests/ 下任何代码/脚本/测试 | {{EGV_HOME}}/org-harness/tdd-spec.md | #scope（触发时点）→ #rules |
| 编辑/替换来自富文本（Word/飞书/Notion/WPS/网页）的 Markdown 内容，或 Edit 报 String to replace not found 疑似 Unicode 字符问题时 | {{EGV_HOME}}/org-harness/agent-shell.md | #unicode-normalize |
| 新建任何目录；移动/重命名任何已入库文件；在 docs/、artifacts/、tests/、scripts/ 下新增文件 | .egv/folder-convention.md | #trigger |
| 创建、修改 Skill/Tool（含需求拆解、边界划分、SKILL.md 编写） | {{EGV_HOME}}/skill-spec/ | 按需读取对应文件 |
| 执行任何删除命令；任何 git 写操作（add/commit/push）；安装/执行项目脚本入口之外的命令 | {{EGV_HOME}}/org-harness/agent-shell.md | #allowlist 与 #denylist |
| 任何代码生成、重构、缺陷修复任务收尾（宣布完成/交付前） | {{EGV_HOME}}/org-harness/evidence-policy.md 与 {{EGV_HOME}}/org-harness/harness-rules.md | #scope 取证范围；§2.8 收尾自检 |
| 用户要求与规则冲突、或要求跳过某条规则时 | {{EGV_HOME}}/org-harness/exception-workflow.md | #process |
| 梳理需求、编写方案/plan 文档、进入开发前的方案设计 | {{EGV_HOME}}/org-harness/plan-spec.md | #plan-template 与 #gate |
| 编写 / 修改 SAD、架构设计文档、系统方案设计（URS 确认后、PRD 前；多模块或边界有争议时强制，单模块小功能豁免） | {{EGV_HOME}}/doc-std/SAD模版.md | #writing-contract |
| 编写 / 修改 PRD、产品需求文档、需求规格说明书（requirement 阶段产物） | {{EGV_HOME}}/doc-std/PRD模版.md | #writing-contract |
| 编写 / 修改 FDS、功能设计说明书、详细设计文档（PRD 冻结后、plan 前） | {{EGV_HOME}}/doc-std/FDS模版.md | #writing-contract；上游 PRD 冻结与 FDS 冻结关卡见 harness-rules.md §2.2 设计阶段 |
| 执行任何测试、校验、构建、启动命令前 | .egv/project-baseline.md | #project-commands |
| 新仓库接入/继承组织规则基线；向 Claude Code 以外的 agent 分发规则文件 | {{EGV_HOME}}/org-onboarding.md（分发映射细则另读 {{EGV_HOME}}/agent-adaptation.md） | #onboarding；条件步骤见 #multi-agent |
| 症状式提问、模糊报障、环境断言求证（"不起作用""没生效""帮我看看为什么""我已经装了X"类输入） | {{EGV_HOME}}/skills/intent-restore-forensic/SKILL.md | 正文四步协议（SKILL.md 无显式锚点，全文必读） |

读完必读文件后，用一两句话向用户复述你将遵守的关键约束，再动手执行。

## ① 项目架构概览 {#architecture-overview}
### 模块划分 & 分层边界
- **项目类型**：{{PROJECT_KIND}}
- **技术栈**：{{TECH_STACK}}
- **架构分层与核心目录**：{{ARCHITECTURE}}

### 关键目录职责
- 目录落位详见 `.egv/folder-convention.md` `#project-layout` 与 `#structure`。
> 新增文件/模块前，校验是否匹配分层边界，禁止跨层依赖。

## ② 工程命令 {#project-commands}
> Verify GREEN 校验流程，**必须使用本小节定义命令，禁止自行替换**。除特别注明外，在项目根目录执行。

```bash
# 项目测试命令（与 .egv/guard-config.json test.command 一致）
{{TEST_COMMAND}}

# 交付前闸口（聚合 §2.8：SI 校验 + 全量测试 + 覆盖率门槛 + e2e 格式校验）
egv gate
```

> 备注：如需补充项目专属 Lint、构建、本地启动命令，可直接追加在本小节下方；本机环境偏好见用户全局 `~/.claude/CLAUDE.md` 个人区，不得覆盖本小节约束。

## ③ 项目特有约定 {#project-conventions}
### 分支策略
{{BRANCH_STRATEGY}}

### 提交规范
推荐使用 Conventional Commits（`type(scope): message`），具体以团队仓库历史习惯为准。

### 模块 owner 映射
{{OWNERS}}

### 合并评审约定
> 项目从项目代码合并到产品主干时的评审标准；无此场景时可裁剪。
- 项目特有的垂直边界、技术分层及目录映射在此定义
- 通用安全红线与代码质量约束见 harness-rules.md §2.4/§2.5
- 评审输出应包含：边界判定、目标位置、改造清单、风险等级

## ⑤ 目录守卫配置 {#guard-config}
> 定义 AI 禁止自动创建新目录的子目录列表；变更须经人工审批。

本小节配置落位为 `.egv/guard-config.json`，被三端守卫 hook 实时读取，作为二级目录写入拦截的数据源。

- **当前受保护子目录**：{{PROTECTED_SUBDIRS}}

### 受保护子目录列表

配置格式（JSON）：
```json
{
  "protected_subdirs": ["frontend", "backend"]
}
```

- `protected_subdirs`: 字符串数组，每个元素为项目根目录下的直接子目录名
- 默认值为空数组 `[]`（仅启用顶层拦截）
- 配置示例场景：
  - monorepo 中 `frontend/` 和 `backend/` 由不同团队维护，AI 无权在任一子目录下自动创建新目录
  - 微服务架构中 `services/` 下各服务目录由服务 owner 管控

### 项目类型（greenfield / brownfield）

`guard-config.json` 可选 `project_type` 键（缺省 `greenfield`）：
- `greenfield`：SI-03 根契约意图条数失败为硬失败；
- `brownfield`：交付闸口对 SI-03 降级为 WARN（org-onboarding brownfield 口径：存量+追加导致意图计数差异属预期）。

### 覆盖率门槛配置（可覆盖基线）

`guard-config.json` 可选 `coverage` 键，为交付闸口（`egv gate`）提供覆盖率门槛（harness-rules §2.6 默认 80%，可项目覆盖）：

```json
"coverage": {
  "target": "src",
  "fail_under": 80,
  "omit": ["*/migrations/*"]
}
```

- `target`：被测代码目录（相对项目根）；不配置或路径不存在时的行为由 `required` 决定
- `required`（bool，缺省 false）：true 时 target 未配置/不存在 → 闸口 FAIL；false 时 → WARN 跳过
- `report_file`（str，缺省空）：配置自定义 `test.command` 时，闸口在命令执行后检查该覆盖率产物文件是否存在（如 jest 的 `coverage/coverage-summary.json`）
- `fail_under`：分支覆盖率下限（测量方式 `--cov-branch`）
- `omit`：不计入覆盖率的文件 glob 列表（典型场景：仅作为子进程执行的脚本，如校验入口脚本）
- 前置依赖：pytest-cov（配置 coverage 的项目须安装）
- 覆盖率报告落位 `artifacts/evidences/test/coverage.xml`（tdd-spec #test-artifact）

### 自定义测试命令（非 pytest 项目可选）

`guard-config.json` 可选 `test` 键，覆盖交付闸口第 2 步的默认测试命令（默认 `pytest tests/ -q`）：

```json
"test": { "command": ["npm", "test"] }
```

- `command`：JSON 字符串数组，按元素直接执行（避免 shell 引号/注入问题）
- 配置后 pytest-cov 覆盖率门槛不再适用——覆盖率由项目命令自行保证（如 jest `--coverage` 自带阈值），闸口仅断言命令退出码
- 未配置时行为不变：pytest tests/ + 覆盖率门槛

### E2E 用例门槛（可覆盖基线）

`guard-config.json` 可选 `e2e` 键：

```json
"e2e": { "required": false }
```

- `required`（bool，缺省 false）：`tests/e2e/` 不存在时的行为——false 时闸口 WARN 跳过（懒落位约定）；true 时闸口 FAIL。
  目录存在但无任何 `TC-*.md` 用例文件时，无论该开关取值均 FAIL。

### 变更审批

修改 `.egv/guard-config.json` 须走例外审批（ref:{{EGV_HOME}}/org-harness/exception-workflow.md#process），
因为该配置直接影响 hook 的拦截范围，属于"影响组织级规则执行效果"的变更。

## ④ 组织规则裁剪 & 启用指针 {#org-rule-selection}
> 组织通用 org-rules 指针列表，本项目启用/裁剪说明
1. 启用：TDD 纪律 ref:{{EGV_HOME}}/org-harness/tdd-spec.md#rules
2. 启用：目录约定 ref:./.egv/folder-convention.md#structure
3. 启用：取证要求 ref:{{EGV_HOME}}/org-harness/evidence-policy.md#artifact
4. 启用：例外审批 ref:{{EGV_HOME}}/org-harness/exception-workflow.md#process
5. 启用：Agent 权限矩阵 ref:{{EGV_HOME}}/org-harness/agent-capability-rules.md#matrix-rules；禁止修改 `config/secrets/` 及本机组织包 `{{EGV_HOME}}/`。
