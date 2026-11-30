# org-onboarding.md 组织级规则继承与发布 SOP

> 版本：v1.30（2026-11-30）
> 变更 2026-11-30：新增云端分发与一行命令接入体系——提供 `install.ps1` / `install.sh`（一键克隆本仓库至 `~/.egv-std` 并注册 `PATH`）、`egv.cmd` / `egv` 与 `scripts/egv.py`（`egv init` / `egv upgrade` / `egv gate`）、`scripts/cursor_guard.py` 及三份空白模板 `project-harness/*.template.*`；每个项目在根目录运行 `egv init` 即可生成独立 `.egv/` 并同时启用 Cursor、Claude Code、Codex 三端规则与守卫；`guard_core.py` 新增 `.egv/manifest.json` 跨目录定位、`EGV_HOME` 绝对路径写保护与 Codex `apply_patch` 校验。v1.29→v1.30。
> 变更 2026-10-22：指针触发按规则类型泛化——新增 `scripts/hook-session-remind.py`（SessionStart 每会话纪律卡注入：查表/TDD/收尾闸口取证/症状式输入四类行为纪律的确定性 L1 增强，是否执行依赖模型注意力为 harness 既定取舍；目录守卫类已由 PreToolUse 机器强制、产物关卡类归机制层不在本卡范围），`.claude/settings.json` 模板注册 SessionStart，REQUIRED_FILES 登记。v1.28→v1.29。
> 变更 2026-10-22：①指针触发稳定性强化——新增 `scripts/hook-remind-intent.py`（UserPromptSubmit hook：症状式输入触发词确定性注入意图澄清提醒，Claude Code 通道经 `.claude/settings.json` 模板注册；Codex 通道待实证，自律兜底见 agent-adaptation-codex.md R7）；②新增 `.cursor/rules/egv-std.mdc` 模板（Cursor 动作→必读查表，派生自 project-baseline v1.14），onboarding 新增步骤 4c 复制到项目根 `.cursor/rules/`；③verify-instruction-files.py REQUIRED_FILES 登记新脚本；④一键继承指令与手动拷贝 prompt 同步（4c/3c、前置条件与 .gitignore 补 .cursor/）。v1.27→v1.28。
> 变更 2026-10-22：新增 `skills/` 目录——包内沉淀组织标准 Skill「intent-restore-forensic」（症状式/模糊输入的意图还原取证协议），指针注入式分发：不拷贝到项目 `.claude/skills/`，由根契约第 10 条意图 + 动作→必读映射表触发行引导命中，覆盖 Claude Code / Codex CLI / Cursor 等全部读取根契约的平台。同步变更：AGENTS.md v1.6→v1.7 新增第 10 条意图（内嵌口语触发词）、project-baseline.md v1.13→v1.14 新增触发行、verify-instruction-files.py REQUIRED_FILES 登记 SKILL.md、#package-layout 目录树与 §5 只读清单登记 skills/、手动拷贝 prompt 前置条件补 skills/、步骤 5 新增技能指针冒烟（可选）。v1.26→v1.27。
> 变更 2026-10-21：①harness-rules.md v1.6→v1.7——§2 阶段超时新增 design 基线（完整 60 分钟 / 微变更轻量 15 分钟，可覆盖）、§2.2 新增微变更轻量模式条款（≤1 文件且 ≤50 行，阶段不豁免、产物可压缩、契约变更禁用）；②FDS模版 元信息新增「降级模式」字段、写作约定新增第 10 条（微变更轻量模式，与 SAD 写作约定第 8 条同构）。v1.25→v1.26。
> 变更 2026-10-21：doc-std/ 新增 SAD模版.md（URS 确认后、PRD 前的架构设计模版；harness-rules §2.1 登记为条件产物：多模块或边界有争议项目强制、单模块小功能豁免）；同步变更：AGENTS.md v1.5→v1.6 第 9 条意图扩展至 SAD 并补自然语言术语、project-baseline.md v1.12→v1.13 新增 SAD 触发行与三行同义词扩展、harness-rules.md v1.5→v1.6 §2.1 登记 SAD、verify-instruction-files.py REQUIRED_FILES 登记 SAD模版.md、#package-layout 与 §5 只读清单同步。v1.24→v1.25。
> 变更 2026-10-21：步骤 4b 同步三模式覆盖口径（CLI / VS Code 插件 / Desktop App，插件已实证）与 daemon 重启提醒（信任记录变更后不重启会静默不生效）。v1.23→v1.24。
> 变更 2026-10-21：①新增 Codex CLI 守卫 hook 支持——包内新增 `.codex/hooks.json` 模板、`scripts/guard_core.py`（规则引擎，自 hook-guard-top-level.py 下沉）、`scripts/hook-guard-codex.py`（Codex 协议薄壳）；②步骤 4 拆分 4a（Claude Code）/ 4b（Codex），一键继承指令、手动拷贝 prompt、详细步骤三处同步；③#package-layout 目录树与 §5 只读清单登记新文件；④流程 4 hook 冒烟新增 Codex 通道。v1.22→v1.23。
> 变更 2026-10-20：①guard-config 首次接入改为以 guard-config.template.json 为起点生成实例（步骤 3/§2.1/§3.3/§4.3 四处同步，配合 G04 模板/实例分离）；②§4.3 补 project_type 配置规则。v1.21→v1.22。
> 变更 2026-10-20：①§4.3 标题补 {#guard-config-onboarding} 显式锚点（修复 project-baseline.md #guard-config 的悬空引用，G06）。v1.20→v1.21。
> 变更 2026-10-20：①新增 doc-std/ 目录（AI 文档标准模版：PRD模版.md、FDS模版.md，编写/修改 PRD、FDS 时动作→必读）；②AGENTS.md v1.4→v1.5 新增第 9 条 PRD/FDS 模版强制意图；③project-baseline.md v1.9→v1.10 动作→必读映射表新增两个触发行；④verify-instruction-files.py REQUIRED_FILES 登记 doc-std 两份模版（纳入 SI-01 齐套与 SI-02 指针校验范围）；⑤#package-layout 目录树与 §5 只读清单同步登记 doc-std/。v1.19→v1.20。
> 变更 2026-10-14：①新增富文本 Unicode 归一化工具 `scripts/unicode-normalize.py`（Word/飞书/Notion/WPS 导出内容导致 Edit 匹配失败的排查修复工具）——agent-shell.md v1.3 白名单新增 #unicode-normalize 小节、project-baseline.md v1.9 动作→必读映射表新增触发行、#package-layout 目录树同步登记；②SI-03 校验语义修正——verify-instruction-files.py 意图条数不再硬编码 7 条，改为「≥7 且双写两文件一致」（AGENTS.md v1.4 起为 8 条），同步更新本文件 3 处 SI-03 引用与 2 处意图条数描述。v1.18→v1.19。
> 变更 2026-09-30：步骤 5 与 4.3 guard-config 适配 prompt 新增测试技术栈确认引导——非 pytest 项目须配置 test.command（配合 project-baseline.md v1.8）。v1.17→v1.18。
> 变更 2026-09-30：新增交付闸口 scripts/verify-delivery-gate.sh（harness-rules §2.7 聚合入口）；templates-test 新增 sync-test/ 模板与 e2e/TC-DELIVERY-001.md 模板；步骤 5 增加 sync-test 模板复制。v1.16→v1.17。
> 变更 2026-09-29：#package-layout 目录树新增 `skill-spec/` 目录（Skill/Tool 拆分与编写参考标准）。v1.15→v1.16。
> 变更 2026-09-29：新增二级目录写入拦截机制——project-baseline.md 新增 #guard-config、hook-guard-top-level.py 支持从 guard-config.json 读取受保护子目录、onboarding 步骤新增 guard-config 配置询问（Q13）。v1.14→v1.15。
> 变更 2026-09-29：新增【手动拷贝后专用 prompt】（#ai-prompt-post-copy），跳过"复制交付包"步骤，直接从根契约处理开始执行，适配用户手动拷贝场景。v1.13→v1.14。
> 变更 2026-09-29：onboarding 步骤新增 `.gitignore` 排除 `docs/egv-std/`（组织交付包由组织统一管理分发，项目侧不纳入 git 版本控制）；同步更新【一键继承指令】步骤 5、详细执行步骤 #step-5-init-verify。v1.12→v1.13。
> 变更 2026-09-29：新增 #project-harness-adaptation 项目适配指南（project-baseline.md / folder-convention.md 适配方法、必须填写/可裁剪/不可裁剪三级分类、行业最佳实践），org-onboarding.md v1.10→v1.11。
> 变更 2026-09-29：`folder-convention.md` 从 `org-harness/` 移至 `project-harness/`（应用户要求：目录结构约定与具体项目复杂度/场景相关，属于项目可裁剪区），同步更新全包引用路径、SI 校验 REQUIRED_FILES、#package-layout 目录树、动作→必读映射表、hook 引用字符串等；无内容语义变更。
> 变更 2026-09-29：统一规范源——`org-harness/AGENTS.md` 合并原 CLAUDE.md 7 条意图 + 角色矩阵，成为唯一根契约源；greenfield/brownfield 部署均改为从 AGENTS.md 双写至根 CLAUDE.md 与 AGENTS.md；SI-03 取消总行数限制。
> 载体指针：ref:./docs/egv-std/org-onboarding.md#onboarding
> 目的：让组织内任意开发人员的任意仓库，能以最小成本继承同一套 Harness 规则基线（拉齐各环境要求水平）。

## 交付包目录结构

```
docs/egv-std/
├── org-onboarding.md                          # 本文件：组织级规则继承与发布 SOP（AI 执行入口）
├── agent-adaptation.md                        # 多 Agent 环境规则分发映射
├── .claude/
│   └── settings.json                          # Claude Code L2 配置模板（PreToolUse hook）
├── .codex/
│   └── hooks.json                             # Codex CLI L2 配置模板（PreToolUse hook，v1.23 起）
├── .cursor/
│   └── rules/
│       └── egv-std.mdc                        # Cursor 动作→必读查表（alwaysApply，派生自 project-baseline v1.14）
├── org-harness/                               # 组织级规范源（项目侧只读）
│   ├── AGENTS.md                              # 统一规范源：组织意图清单 + 角色能力矩阵
│   ├── tdd-spec.md                            # TDD 开发纪律细则
│   ├── harness-rules.md                       # Harness 引擎规则体系
│   ├── evidence-policy.md                     # 取证工件策略
│   ├── exception-workflow.md                  # 例外审批流程
│   ├── plan-spec.md                           # SDD plan 阶段细则
│   ├── agent-comm.md                          # 多 Agent 通信协议
│   ├── agent-shell.md                         # Shell 准入白/黑名单
│   ├── agent-capability-rules.md              # 能力权限矩阵细则
│   └── templates-test/                      # tests 五层 README 模板库
│       ├── unit/README.md
│       ├── integration/README.md
│       ├── contract/README.md
│       ├── e2e/README.md
│       ├── regression/README.md
│       ├── e2e/TC-DELIVERY-001.md           # 交付闸口验收用例模板（e2e 懒落位参考）
│       └── sync-test/                       # 模板同步测试（步骤 5 复制到 tests/unit/scripts/）
├── project-harness/                           # 项目级可裁剪区（项目侧可修改）
│   ├── project-baseline.md                    # 项目专属基线模板
│   ├── folder-convention.md                   # 仓库目录与文件命名约定
│   └── guard-config.json                      # 目录守卫配置（受保护子目录列表）
├── doc-std/                                   # AI 文档标准模版（编写/修改 SAD、PRD、FDS 时动作→必读）
│   ├── SAD模版.md                             # SAD 统一模版（URS 后、PRD 前；条件产物，含写作约定）
│   ├── PRD模版.md                             # PRD 统一模版（含写作约定，面向 AI Coding Agent 的契约）
│   └── FDS模版.md                             # FDS 统一模版（面向 Plan 生成，含写作约定）
├── skill-spec/                                # Skill/Tool 拆分与编写参考标准（创建/修改 Skill/Tool 时必读）
│   ├── Skill 基础模版.md                      # Skill 目录结构、SKILL.md 格式规范
│   ├── Skill_Tool 边界划分标准.md             # Skill 与 Tool 的权责边界、判定标准
│   └── Skill 需求拆解操作手册.md              # 需求拆解七步流程、二元拆分清单
├── skills/                                    # 组织标准 Skill（指针注入式分发，不拷贝到 .claude/skills/）
│   └── intent-restore-forensic/               # 症状式/模糊输入的意图还原取证协议（AGENTS.md 第 10 条意图引导命中）
│       ├── SKILL.md                           # 四步协议主体（意图还原→取证→分级澄清→行动门禁）
│       └── references/                        # 提问题库（含信息通道路由表）与完整示范案例
└── scripts/                                   # 脚本规范源（项目侧不复制，原位执行）
    ├── hook-guard-top-level.sh                # PreToolUse 守卫 hook（Claude Code，bash 入口）
    ├── hook-guard-top-level.py                # PreToolUse 守卫 hook（Claude Code，协议薄壳）
    ├── hook-guard-codex.py                    # PreToolUse 守卫 hook（Codex CLI，协议薄壳，v1.23 起）
    ├── hook-remind-intent.py                  # UserPromptSubmit 提醒 hook（症状式输入确定性触发，v1.28 起）
    ├── hook-session-remind.py                 # SessionStart 纪律卡注入 hook（每会话 L1 增强，v1.29 起）
    ├── guard_core.py                          # 守卫规则引擎（双平台薄壳共用核心，v1.23 起）
    ├── verify-instruction-files.sh            # 指令文件静态完整性校验（bash 入口）
    ├── verify-instruction-files.py          # 指令文件静态完整性校验（Python 实现）
    ├── validate-e2e-cases.sh                  # E2E 用例文件机器校验（bash 入口）
    ├── validate_e2e_cases.py                # E2E 用例文件机器校验（Python 实现）
    ├── run-unit-tests.sh                      # 统一测试入口（pytest）
    ├── verify-delivery-gate.sh                # 交付闸口（聚合 §2.8 收尾自检）
    └── unicode-normalize.py                   # 富文本 Unicode 归一化（Edit 匹配失败排查修复，agent-shell.md #unicode-normalize）
```

---

## 第一部分：面向使用方——如何在项目中继承本包{#onboarding}

### 0. 推荐方式：一行命令接入（云端本机包 + `egv init`）

1. **每台电脑安装一次**（将本仓库拉取至 `~/.egv-std` 并自动加入用户 `PATH`）：
   - Windows PowerShell：`irm https://raw.githubusercontent.com/zykgithub1/egv-std/main/install.ps1 | iex`
   - macOS / Linux：`curl -fsSL https://raw.githubusercontent.com/zykgithub1/egv-std/main/install.sh | bash`
2. **每个项目根目录运行一次**：
   ```bash
   egv init
   ```
   按提示填写 7 项项目配置后，自动生成 `.egv/` 专属基线，并同时配置与冒烟验证 **Cursor**、**Claude Code**、**Codex CLI** 三端规则与守卫 hook。
3. **日常升级与交付闸口**：
   - 更新本机规则包（不影响任何项目 `.egv/`）：`egv upgrade`
   - 运行收尾交付闸口：`egv gate`

---

> 下文为传统「手动将交付包拷贝到 `docs/egv-std/`」的兼容指引，仅供尚未切换到 `egv init` 的存量项目对照。

### 1. 快速判断：你的项目属于哪种场景？

| 场景                             | 判定条件                                                  | 处理方式                                                                  |
| -------------------------------- | --------------------------------------------------------- | ------------------------------------------------------------------------- |
| **greenfield**（全新仓库） | 项目根目录**不存在** `CLAUDE.md` 或 `AGENTS.md` | AI 直接执行【一键继承指令】全部步骤                                       |
| **brownfield**（存量仓库） | 项目根目录**已存在** `CLAUDE.md` 或 `AGENTS.md` | AI 执行【一键继承指令】，但根契约采用**追加模式**（不覆盖已有内容） |
| **更新**（已接入过）       | 项目已存在`docs/egv-std/` 且版本较旧                    | 由管理方按【管理方：版本同步流程】执行，个人开发者等待组织通知            |

---

### 2. AI 一键继承指令（用户可复制粘贴给 AI）

> **使用方法**：将下方代码块中的内容完整复制，粘贴给 AI（Claude Code / Cursor / Copilot 等）。AI 读到后会自动按步骤执行。

```
【任务】将组织 Harness 规则交付包接入当前项目。

【必读文件】
1. 本文件（org-onboarding.md）——按场景选择执行步骤
2. docs/egv-std/org-harness/AGENTS.md——组织意图与角色矩阵（唯一规范源）
3. docs/egv-std/project-harness/project-baseline.md——项目基线模板
4. docs/egv-std/project-harness/folder-convention.md——目录结构模板

【执行前判断】
- 若项目根目录不存在 CLAUDE.md 和 AGENTS.md → greenfield，按步骤 1~5 执行
- 若项目根目录已存在 CLAUDE.md 或 AGENTS.md → brownfield，按步骤 1~5 执行，但步骤 2 改为"追加模式"
- 若项目已存在 docs/egv-std/ → 停止执行，报告"项目已接入组织包，如需更新请联系管理方"

【执行步骤】
步骤 1：复制交付包
- 确认当前项目根目录为仓库根（向上查找包含 .git 或 README.md 的目录）
- 将组织包 docs/egv-std/ 整树复制到当前项目同路径（保持目录结构不变）
- 确认复制后路径：当前项目/docs/egv-std/ 存在且文件齐全

步骤 2：处理根契约（greenfield=双写 / brownfield=追加）
- greenfield：将 docs/egv-std/org-harness/AGENTS.md 完整内容同时写入项目根 CLAUDE.md 与 AGENTS.md（两个文件内容完全一致）
- brownfield：对项目根已有的 CLAUDE.md 和 AGENTS.md，分别在其末尾追加 AGENTS.md 完整内容，追加前插入分隔注释：
  <!-- 以下为组织规则基线（docs/egv-std/org-harness/AGENTS.md 完整内容，org-onboarding 接入追加，勿删除） -->
- brownfield 追加完成后，确认文件已有内容保持原样，一行不改

步骤 3：适配 project-harness（本项目专属配置）
- 读取 docs/egv-std/project-harness/project-baseline.md，识别所有 xxx 占位符
- 读取 docs/egv-std/project-harness/folder-convention.md，识别所有 xxx 占位符
- 向人类确认以下信息（逐项询问，等待答复）：
  1. 项目技术栈（语言、框架、版本）
  2. 项目类型（default / e-commerce / finance / 其他）
  3. 测试工具链命令（如 uv run pytest / npm test / cargo test 等）
  4. 架构分层（单体/微服务，各层目录名）
  5. 模块 owner 映射（按实际团队填写）
  6. 分支策略偏好（GitFlow / Trunk-based）
  7. 受保护子目录（可选）：项目根目录下有哪些子目录不允许 AI 自动创建新目录？（如 frontend、backend；如不需要则填"无"）
- 根据人类答复，填充 project-baseline.md 和 folder-convention.md 中的占位符
- 以 docs/egv-std/project-harness/guard-config.template.json 为起点生成 guard-config.json，再按受保护子目录、测试技术栈与项目类型（greenfield/brownfield）答复填写
- 填充完成后，向人类展示修改摘要，等待确认

步骤 4a：安装 L2 配置（Claude Code 守卫 hook）
- 检查项目是否已有 .claude/settings.json：
  - 若无：创建 .claude/，复制 docs/egv-std/.claude/settings.json
  - 若有：合并 hooks.PreToolUse，不覆盖已有键（permissions 等保持原值）
- 验证 hook 命令路径：bash docs/egv-std/scripts/hook-guard-top-level.sh
- 执行冒烟验证：echo '{"tool_name":"Bash","tool_input":{"command":"mkdir __probe__"}}' | bash docs/egv-std/scripts/hook-guard-top-level.sh
  - 预期结果：exit=2，输出"顶层写入拦截"
  - 冒烟完成后清理探针目录（避免影响后续测试）：`rm -rf __probe__`

步骤 4b：安装 L2 配置（Codex CLI 守卫 hook）
- 检查项目是否已有 .codex/hooks.json：
  - 若无：创建 .codex/，复制 docs/egv-std/.codex/hooks.json
  - 若有：合并 hooks.PreToolUse，不覆盖已有键
- 前置假设：codex 在仓库根目录启动（hook 命令为相对路径，与 4a 同口径）
- 指导人类完成一次性信任（Codex 机制：未信任 hook 在会话中静默跳过）：
  1. 在项目根执行以下 PowerShell 片段（计算 trusted_hash 并追加写入 ~/.codex/config.toml；
     算法与实证见 artifacts/evidences/codex-hook-payload-evidence.md F9）：
     ```powershell
     $hooksPath = (Resolve-Path .).Path + "\.codex\hooks.json"
     $cfg = Get-Content $hooksPath -Raw -Encoding UTF8 | ConvertFrom-Json
     $h = $cfg.hooks.PreToolUse[0].hooks[0]
     $ident = [ordered]@{ event_name = "pre_tool_use"
       hooks = @([ordered]@{ async = $false; command = $h.command; timeout = $h.timeout; type = "command" })
       matcher = $cfg.hooks.PreToolUse[0].matcher }
     $json = $ident | ConvertTo-Json -Compress -Depth 5
     # 键序须为字母序（Codex 指纹算法）：event_name < hooks < matcher，内层 async < command < timeout < type
     $hash = "sha256:" + [BitConverter]::ToString(
       [Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($json))
     ).Replace("-", "").ToLower()
     # TOML 字面串（'...'）不处理转义：反斜杠原样写入，且变量后接冒号须用 ${} 界定
     $key = "[hooks.state.'${hooksPath}:pre_tool_use:0:0']"
     Add-Content "$env:USERPROFILE\.codex\config.toml" "`n$key`ntrusted_hash = `"$hash`""
     ```
  2. 确认 ~/.codex/config.toml 出现对应 [hooks.state....] 段
  3. 非 git 仓库还需将项目目录加入 [projects] trust_level = "trusted"
- 执行冒烟验证（人类在 codex 会话中）：让 codex 执行 mkdir __probe__ → 预期被拦截并回显拦截原因；
  再执行只读命令（ls docs/egv-std/scripts/）→ 预期放行
- 冒烟完成后清理探针目录（避免影响后续测试）：`rm -rf __probe__`
- 若团队不使用 Codex，可跳过本步骤（agent-adaptation-codex.md R3 自律条款兜底）

步骤 4c：安装 Cursor 规则（动作→必读查表）
- 检查项目是否已有 .cursor/rules/egv-std.mdc：
  - 若无：创建 .cursor/rules/，复制 docs/egv-std/.cursor/rules/egv-std.mdc
  - 若有：以包内模板版本为准更新（该文件为派生查表，源为 project-baseline.md #action-triggers）
- 验证：.cursor/rules/egv-std.mdc 存在且 frontmatter 含 alwaysApply: true
- 若团队不使用 Cursor，可跳过本步骤

步骤 5：初始化目录与校验
- mkdir -p docs artifacts/evidences tests/unit
- 创建/更新 .gitignore 排除.claude，.codex，.cursor，AGENTS.md，CLAUDE.md，docs/egv-std/（若 .gitignore 不存在则新建，若存在则追加 `.claude，.codex，.cursor，AGENTS.md，CLAUDE.md，docs/egv-std/`）
- 从 docs/egv-std/org-harness/templates-test/unit/ 复制 README.md 到 tests/unit/README.md
- 从 docs/egv-std/org-harness/templates-test/sync-test/ 复制 test_templates_sync.py 到 tests/unit/scripts/（README 模板漂移校验，纳入常规 pytest）
- 执行：bash docs/egv-std/scripts/verify-instruction-files.sh
  - greenfield：全项通过（允许 SI-06 WARN）
  - brownfield：允许 SI-03「根契约意图条数」对两个文件均失败（存量+追加导致意图计数模糊，预期差异），其余必须通过
- （可选）技能指针冒烟：确认 docs/egv-std/skills/intent-restore-forensic/SKILL.md 存在（SI-01 已覆盖）；新会话输入一条症状式消息（如"我装了X为什么不起作用"），确认回复含意图还原结构
- 报告接入完成

【执行要求】
- 每步完成后简要报告执行结果
- 遇到【人工输入】步骤时暂停，等待人类答复后再继续
- 遇到错误立即停止并报告，不得自行绕过
```

### 2.1 手动拷贝后专用 prompt（跳过"复制交付包"步骤）

> **适用场景**：用户已手动将 `docs/egv-std/` 拷贝到项目目录，现在需要 AI 继续执行后续步骤（处理根契约 → 适配 project-harness → 安装 L2 配置 → 初始化校验）。
> **使用方法**：将下方代码块中的内容完整复制，粘贴给 AI。AI 读到后自动执行。

```
【任务】继续将组织 Harness 规则交付包接入当前项目（手动拷贝已完成）。

【前置条件】（AI 执行前自检）
- 确认项目根目录存在 `docs/egv-std/` 且文件齐全（至少包含 org-harness/、project-harness/、scripts/、skills/、.claude/、.codex/、.cursor/）
- 若不存在 → 停止执行，报告"请先手动拷贝组织交付包 docs/egv-std/ 到项目根目录"
- 若存在 → 继续执行以下步骤

【必读文件】
1. docs/egv-std/org-onboarding.md —— 本 SOP 文档（如遇细节问题查阅）
2. docs/egv-std/org-harness/AGENTS.md —— 组织意图与角色矩阵（唯一规范源）
3. docs/egv-std/project-harness/project-baseline.md —— 项目基线模板
4. docs/egv-std/project-harness/folder-convention.md —— 目录结构模板

【执行前判断】
- 若项目根目录不存在 CLAUDE.md 和 AGENTS.md → greenfield，按步骤 1~4 执行
- 若项目根目录已存在 CLAUDE.md 或 AGENTS.md → brownfield，按步骤 1~4 执行，但步骤 1 改为"追加模式"
- 若项目已存在 CLAUDE.md 且其中已包含"组织规则基线"分隔注释 → 停止执行，报告"项目已接入组织包，如需更新请联系管理方"

【执行步骤】
步骤 1：处理根契约（greenfield=双写 / brownfield=追加）
- greenfield：将 docs/egv-std/org-harness/AGENTS.md 完整内容同时写入项目根 CLAUDE.md 与 AGENTS.md（两个文件内容完全一致）
- brownfield：对项目根已有的 CLAUDE.md 和 AGENTS.md，分别在其末尾追加 AGENTS.md 完整内容，追加前插入分隔注释：
  <!-- 以下为组织规则基线（docs/egv-std/org-harness/AGENTS.md 完整内容，org-onboarding 接入追加，勿删除） -->
- brownfield 追加完成后，确认文件已有内容保持原样，一行不改

步骤 2：适配 project-harness（本项目专属配置）
- 读取 docs/egv-std/project-harness/project-baseline.md，识别所有 xxx 占位符
- 读取 docs/egv-std/project-harness/folder-convention.md，识别所有 xxx 占位符
- 向人类确认以下信息（逐项询问，等待答复）：
  1. 项目技术栈（语言、框架、版本）
  2. 项目类型（default / e-commerce / finance / 其他）
  3. 测试工具链命令（如 uv run pytest / npm test / cargo test 等）
  4. 架构分层（单体/微服务，各层目录名）
  5. 模块 owner 映射（按实际团队填写）
  6. 分支策略偏好（GitFlow / Trunk-based）
  7. 受保护子目录（可选）：项目根目录下有哪些子目录不允许 AI 自动创建新目录？（如 frontend、backend；如不需要则填"无"）
- 根据人类答复，填充 project-baseline.md 和 folder-convention.md 中的占位符
- 以 docs/egv-std/project-harness/guard-config.template.json 为起点生成 guard-config.json，再按受保护子目录、测试技术栈与项目类型（greenfield/brownfield）答复填写
- 填充完成后，向人类展示修改摘要，等待确认

步骤 3a：安装 L2 配置（Claude Code 守卫 hook）
- 检查项目是否已有 .claude/settings.json：
  - 若无：创建 .claude/，复制 docs/egv-std/.claude/settings.json
  - 若有：合并 hooks.PreToolUse，不覆盖已有键（permissions 等保持原值）
- 验证 hook 命令路径：bash docs/egv-std/scripts/hook-guard-top-level.sh
- 执行冒烟验证：echo '{"tool_name":"Bash","tool_input":{"command":"mkdir __probe__"}}' | bash docs/egv-std/scripts/hook-guard-top-level.sh
  - 预期结果：exit=2，输出"顶层写入拦截"
  - 冒烟完成后清理探针目录（避免影响后续测试）：`rm -rf __probe__`

步骤 3b：安装 L2 配置（Codex CLI 守卫 hook）
- 检查项目是否已有 .codex/hooks.json：
  - 若无：创建 .codex/，复制 docs/egv-std/.codex/hooks.json
  - 若有：合并 hooks.PreToolUse，不覆盖已有键
- 当前模板额外注册了 UserPromptSubmit（症状输入提醒）和 SessionStart（每会话纪律卡）
  两个事件；Codex 对这两个事件的支持情况见 artifacts/evidences/codex-hook-events-empirical.md
  （本仓库未实测）。若不支持，配置会被静默忽略，由 R7 自律条款兜底
- **一次性信任（非托管 hook 必做）**：Codex 的非托管 hook 首次使用前必须在 TUI 里逐机执行
  `/hooks review` 并 trust；未 trust 的 hook 会静默跳过。需 trust 的 hook 包括：
  1. PreToolUse 目录守卫 hook
  2. UserPromptSubmit 意图提醒 hook（待实证）
  3. SessionStart 纪律卡 hook（待实证）
- 按【一键继承指令】步骤 4b 的 PowerShell 片段指导人类完成一次性信任与冒烟验证
- 若团队不使用 Codex，可跳过本步骤

步骤 3c：安装 Cursor 规则（动作→必读查表）
- 检查项目是否已有 .cursor/rules/egv-std.mdc：
  - 若无：创建 .cursor/rules/，复制 docs/egv-std/.cursor/rules/egv-std.mdc
  - 若有：以包内模板版本为准更新
- 若团队不使用 Cursor，可跳过本步骤

步骤 4：初始化目录与校验
- mkdir -p docs artifacts/evidences tests/unit
- 创建/更新 .gitignore 排除.claude，.codex，.cursor，AGENTS.md，CLAUDE.md，docs/egv-std/（若 .gitignore 不存在则新建，若存在则追加 `.claude，.codex，.cursor，AGENTS.md，CLAUDE.md，docs/egv-std/`）
- 从 docs/egv-std/org-harness/templates-test/unit/ 复制 README.md 到 tests/unit/README.md
- 从 docs/egv-std/org-harness/templates-test/sync-test/ 复制 test_templates_sync.py 到 tests/unit/scripts/（README 模板漂移校验，纳入常规 pytest）
- 执行：bash docs/egv-std/scripts/verify-instruction-files.sh
  - greenfield：全项通过（允许 SI-06 WARN）
  - brownfield：允许 SI-03「根契约意图条数」对两个文件均失败（存量+追加导致意图计数模糊，预期差异），其余必须通过
- （可选）技能指针冒烟：确认 docs/egv-std/skills/intent-restore-forensic/SKILL.md 存在（SI-01 已覆盖）；新会话输入一条症状式消息（如"我装了X为什么不起作用"），确认回复含意图还原结构
- 报告接入完成

【执行要求】
- 每步完成后简要报告执行结果
- 遇到【人工输入】步骤时暂停，等待人类答复后再继续
- 遇到错误立即停止并报告，不得自行绕过
```

---

### 3. 详细执行步骤（AI 执行参考）

> 本节是【一键继承指令】的**详细展开**，供 AI 在执行过程中遇到细节问题时查阅。技术细节与【一键继承指令】完全一致，如有冲突以【一键继承指令】为准。

#### 步骤 1：复制组织交付包

```
【AI 执行】确认仓库根目录 → 将 docs/egv-std/ 整树复制到项目同路径
```

- 交付包固定为 `docs/egv-std/` 一棵树，向项目交付时**原样落位**（保持相对结构不变）
- 组织仓库根实例（AGENTS.md / scripts/）由同步测试 `test_egv_std_sync.py` 强制逐字节一致，**项目侧不建根 scripts/**，一律原位执行包内路径

#### 步骤 2：处理根契约（greenfield 双写 / brownfield 追加）

```
【AI 执行】greenfield：双写实例 / brownfield：完整追加（不覆盖已有内容）
```

- **greenfield**：将 `org-harness/AGENTS.md` 完整内容同时写入项目根 `CLAUDE.md` 与 `AGENTS.md`
- **brownfield**：对已有文件，在末尾追加 AGENTS.md 完整内容，前置分隔注释：

  ```
  <!-- 以下为组织规则基线（docs/egv-std/org-harness/AGENTS.md 完整内容，org-onboarding 接入追加，勿删除） -->
  ```
- brownfield 追加后，文件已有内容保持原样，一行不改

#### 步骤 3：适配 project-harness

```
【人工输入 → AI 执行】由人类确认项目信息 → AI 填充占位符 → 人类确认
```

这是 onboarding 中**唯一需要人类深度参与**的步骤。AI 按以下清单逐项询问，等待答复后填充。

##### 3.1 project-baseline.md 必填清单

| 字段         | 人类需提供的信息                                                 | AI 填充位置            |
| ------------ | ---------------------------------------------------------------- | ---------------------- |
| 技术栈       | 语言、框架、版本号（如 Python 3.11 + FastAPI v0.104）            | #architecture-overview |
| 测试命令     | 实际使用的测试/Lint/构建命令（如`cargo test`、`mvn test`）   | #project-commands      |
| 架构分层     | 单体（MVC/三层架构）或 微服务（services/ 下按服务名拆分）        | #architecture-overview |
| 领域模块     | 实际业务模块名（如 order / payment / inventory）                 | #architecture-overview |
| 分支策略     | GitFlow（中大型团队）或 Trunk-based（小型敏捷团队）              | #project-conventions   |
| 模块 owner   | 人名与模块映射（如`src/order: 张三`）                          | #project-conventions   |
| 覆盖率阈值   | 默认 80%，项目可上浮或下调                                       | 【可覆盖基线参数】     |
| 任务粒度     | 默认 ≤5 分钟/≤100 行，可微调                                   | 【可覆盖基线参数】     |
| 受保护子目录 | 根目录下哪些子目录禁止 AI 自动创建新目录（如 frontend、backend） | guard-config.json      |

##### 3.2 folder-convention.md 必填清单

| 字段     | 人类需提供的信息                                                | AI 填充位置 |
| -------- | --------------------------------------------------------------- | ----------- |
| 源码目录 | 语言惯用目录（如 Java`src/main/java/`、Go `cmd/`/`pkg/`） | #structure  |
| 测试分层 | 小型项目可只保留 unit+e2e；中大型项目全量五层                   | #structure  |
| 命名规则 | camelCase / snake_case / PascalCase 按语言统一                  | #naming     |
| 文件后缀 | `.test.ts` vs `.spec.ts`、`_test.go` vs `_test.py` 统一 | #naming     |

##### 3.3 AI 执行规范（project-harness 适配时）

1. **先读后写**：AI 必须先完整读取 `project-baseline.md` 和 `folder-convention.md`，识别所有 `xxx` 占位符，再向人类提问
2. **逐项确认**：每填完一个字段，向人类展示修改摘要，等待确认后再继续下一个
3. **不可裁剪项保护**：
   - TDD 先行（tdd-spec.md #rules）
   - 顶层目录新建须人工评估（folder-convention.md #folder-change）
   - 例外审批流程（exception-workflow.md #process）
   - `docs/egv-std/` 固定位置、`artifacts/evidences/` 取证目录、中文文件名禁止
4. **最佳实践**：填充完成后，由技术负责人（人类）一次性审核通过，AI 后续编码中**只读不填**
5. **模板起点**：首次配置 guard-config.json 须以 guard-config.template.json 为起点生成实例，不得直接改写实例中的历史值

#### 步骤 4a：安装 L2 配置（Claude Code 守卫 hook）

```
【AI 执行】安装 .claude/settings.json → 冒烟验证
```

- **项目无 `.claude/settings.json`**：`mkdir -p .claude`，直接复制包内 `docs/egv-std/.claude/settings.json`
- **brownfield（已有 `.claude/settings.json`）**：合并且不得覆盖已有键——在 `hooks.PreToolUse` 数组中追加模板 hook 项（已存在同 matcher 项则替换）；`permissions` 等其他键保持原值
- **引用位置**：hook 命令固定为 `bash docs/egv-std/scripts/hook-guard-top-level.sh`，指向**包内规范源**
- **冒烟验证**（顶层拦截）：

  ```bash
  echo '{"tool_name":"Bash","tool_input":{"command":"mkdir __probe__"}}' | bash docs/egv-std/scripts/hook-guard-top-level.sh
  ```

  - 预期：exit=2，输出"顶层写入拦截"
  - `rm -rf __probe__` 需人工或获批后执行
- **冒烟验证**（二级目录拦截，若配置了受保护子目录）：

  ```bash
  # 假设 guard-config.json 中配置了 "frontend" 为受保护子目录
  echo '{"tool_name":"Bash","tool_input":{"command":"mkdir frontend/__probe__"}}' | bash docs/egv-std/scripts/hook-guard-top-level.sh
  ```

  - 预期：exit=2，输出"二级目录写入拦截"

#### 步骤 4b：安装 L2 配置（Codex CLI 守卫 hook）

```
【AI 执行 + 人工信任】安装 .codex/hooks.json → 指导人类一次性信任 → 冒烟验证
```

> 前置：Codex 引擎 ≥ 0.16x（hooks 特性 stable）。覆盖三种使用模式：CLI（codex exec / 交互 TUI）、VS Code 插件（app-server daemon，已实证）、Desktop App（同引擎同配置家目录，安装时确认版本即可）。若团队不使用 Codex 可跳过。

- **安装**（同 4a 合并口径）：
  - 项目无 `.codex/hooks.json`：`mkdir -p .codex`，复制包内 `docs/egv-std/.codex/hooks.json`
  - brownfield 已有：合并 `hooks.PreToolUse`，不覆盖已有键
  - **引用位置**：hook 命令固定为 `uv run --no-project python docs/egv-std/scripts/hook-guard-codex.py`，指向**包内规范源**
- **前置假设**：codex 在仓库根目录启动（hook 命令为相对路径，与 4a 的 bash 入口同口径）
- **协议差异**（与 4a 不同，勿混用）：Codex 薄壳阻断协议为 exit 0 + stdout JSON
  `{"decision":"block","reason":...}`（实证 artifacts/evidences/codex-hook-payload-evidence.md F4）；
  Claude 侧的 exit 2 + 纯文本在 Codex 侧不生效
- **一次性信任**（Codex 安全机制，未信任 hook 在会话中静默跳过；**非托管 hook 必须在 TUI 中逐机 `/hooks review` 并 trust**）：按【一键继承指令】步骤 4b 的
  PowerShell 片段计算 trusted_hash 写入 `~/.codex/config.toml`；非 git 仓库还需将项目目录写入
  `[projects]` trust_level = "trusted"
- 需要 trust 的非托管 hook 至少包括：
  1. `hook-guard-codex.py`（PreToolUse 目录守卫）
  2. `hook-remind-intent.py`（UserPromptSubmit 意图提醒，待实证）
  3. `hook-session-remind.py`（SessionStart 纪律卡，待实证）
- **冒烟验证**（人类在 codex 会话中执行，AI 陪同确认）：
  - 让 codex 执行 `mkdir __probe__` → 预期：被拦截，模型回显「顶层写入拦截」原因
  - 让 codex 执行 `ls docs/egv-std/scripts/` → 预期：放行
  - 若配置了受保护子目录，再验证 `mkdir <子目录>/__probe__` → 预期：「二级目录写入拦截」
- **故障排查**：hook 不触发时，按序排查——
  1. **daemon 缓存**：VS Code 插件/Desktop App 的 daemon 常驻并缓存配置，新增/变更信任记录后
     必须重启 VS Code（或杀掉 codex 进程由插件自动拉起）再验证（最常见原因）；
  2. **信任状态**：用 `RUST_LOG=codex_hooks=debug codex ...` 查看 hooks 发现日志，
     config.toml 键路径大小写须与文件系统一致

#### 步骤 4c：安装 Cursor 规则（动作→必读查表）

```
【AI 执行】复制包内 .cursor/rules/egv-std.mdc → 项目根 .cursor/rules/（无则创建目录）
```

- **位置敏感**：Cursor 只自动加载**项目根** `.cursor/rules/*.mdc`，包内模板路径不在加载范围，必须复制
- 该文件为派生查表（源：project-baseline.md #action-triggers，v1.14），项目侧以包内版本为准更新
- **验证**：`.cursor/rules/egv-std.mdc` 存在且 frontmatter 含 `alwaysApply: true`
- 若团队不使用 Cursor 可跳过

#### 步骤 5：初始化目录与校验

```
【AI 执行】初始化目录 → 复制模板 → 运行 SI 校验 → 报告结果
```

- `mkdir -p docs artifacts/evidences tests/unit`
- **排除组织包于 git**：创建/更新 .gitignore 排除.claude，.codex，AGENTS.md，CLAUDE.md，docs/egv-std/（若 .gitignore 不存在则新建，若存在则追加 `.claude，.codex，AGENTS.md，CLAUDE.md，docs/egv-std/`），确保组织交付包不随项目提交至远程仓库
  ```bash
  if ! grep -q "^docs/egv-std/" .gitignore 2>/dev/null; then
      echo "docs/egv-std/" >> .gitignore
  fi
  ```
- tests/ 只建 unit 层；integration/contract/e2e/regression 四层按 folder-convention.md #structure 懒落位——首次产生该层用例时才建目录，并从 `docs/egv-std/org-harness/templates-test/<层>/` 复制 README 模板
- 复制模板同步测试：`cp docs/egv-std/org-harness/templates-test/sync-test/test_templates_sync.py tests/unit/scripts/`（校验五层 README 与模板库同步；目录不存在则先 `mkdir -p tests/unit/scripts`）
- 确认项目测试技术栈：
  - 非 pytest 项目：必须在 guard-config.json 配置 `test.command`（JSON 字符串数组，如 `["npm", "test"]`），否则交付闸口默认执行 pytest tests/ 会失败
  - pytest 项目（默认）：可选安装 pytest-cov 并在 guard-config.json 配置 coverage 键启用覆盖率门槛
  - 字段说明见 project-baseline.md #guard-config
- **首次校验**：`bash docs/egv-std/scripts/verify-instruction-files.sh`
  - greenfield：全项通过（允许仅 SI-06 类警告）
  - brownfield：允许 SI-03「根契约意图条数」对两个文件均失败（存量+追加导致意图计数模糊，预期差异），其余项必须通过

#### 步骤 6：多 agent 分发（可选）

```
【AI 执行·条件步骤】仅当团队使用 Claude Code 以外的 agent 时触发
```

- AI 必读 `docs/egv-std/agent-adaptation.md` #agent-matrix
- 按映射为目标 agent 生成/更新派生规则文件（如 `.cursor/rules/*.mdc`、`.clinerules`）
- 派生内容一律从 AGENTS.md + docs/ 派生，**禁止独立演化**
- 完成后将变更清单报人类确认

---

### 4. project-harness 适配最佳实践 prompt

> 本节提供可直接使用的 prompt 模板，用于指导 AI 在 onboarding 步骤 3 中完成 project-harness 适配。

#### 4.1 project-baseline.md 适配 prompt

```
【任务】根据当前项目实际情况，填充 docs/egv-std/project-harness/project-baseline.md 中的占位符。

【执行前必读】
1. 先完整读取 project-baseline.md，识别所有 xxx 占位符和【可覆盖基线参数】小节
2. 再读取当前项目的 package.json / Cargo.toml / pyproject.toml / pom.xml 等构建文件（如存在），自动推断技术栈

【向人类确认清单】（逐项询问，等待答复）
Q1: 项目技术栈是什么？（语言 + 框架 + 版本）
Q2: 项目类型？（default / e-commerce / finance / 其他）
Q3: 测试命令是什么？（如 npm test / cargo test / uv run pytest）
Q4: Lint 命令是什么？（如 pnpm lint / cargo clippy / uv run ruff）
Q5: 构建命令是什么？（如 pnpm build / cargo build / uv run build）
Q6: 启动命令是什么？（如 pnpm dev / cargo run / uv run serve）
Q7: 架构分层策略？（单体 MVC / 微服务 / 模块化）
Q8: 各层/各服务目录名？（如 src/domain, src/api, services/order/）
Q9: 分支策略偏好？（GitFlow / Trunk-based）
Q10: 模块 owner 映射？（人名:模块）
Q11: 覆盖率阈值？（默认 80%，可上浮或下调）
Q12: 任务粒度上限？（默认 5 分钟/100 行，可微调）
Q13: 受保护子目录？（项目根目录下哪些子目录不允许 AI 自动创建新目录？如 frontend、backend；monorepo / 多模块场景常见；不需要则填"无"）

【填充规则】
- 只修改 project-baseline.md 内的占位符，不改动组织级规则硬约束
- 【可覆盖基线参数】小节内的数值类参数可自由调整
- 填充完成后，向人类展示 diff 摘要，等待确认后写入
```

#### 4.2 folder-convention.md 适配 prompt

```
【任务】根据当前项目实际情况，填充 docs/egv-std/project-harness/folder-convention.md 中的占位符。

【执行前必读】
1. 先完整读取 folder-convention.md，识别所有 xxx 占位符
2. 扫描当前项目实际目录结构（ls -la / tree），识别已有的目录层级

【向人类确认清单】（逐项询问，等待答复）
Q1: 源码主目录是什么？（如 src/ / src/main/java/ / cmd/ / app/）
Q2: 测试主目录是什么？（如 tests/ / src/test/ / __tests__/）
Q3: 需要哪几层测试？（unit + e2e / unit + integration + e2e / 全量五层）
Q4: 命名规则偏好？（camelCase / snake_case / PascalCase / kebab-case）
Q5: 测试文件后缀约定？（.test.ts / .spec.ts / _test.go / _test.py）
Q6: 是否有领域模块需要命名？（如 order / payment / inventory）
Q7: 是否允许中文文件名？（组织级硬约束：禁止；仅确认项目侧无历史遗留）

【填充规则】
- 只修改 folder-convention.md 内的占位符和目录结构示例
- 不可裁剪项（docs/egv-std/ 固定位置、artifacts/evidences/ 取证目录、中文文件名禁止）保持原样
- 小型项目（<5 模块）允许只保留 unit+e2e，中大型项目按五层全量
- 填充完成后，向人类展示 diff 摘要，等待确认后写入
```

#### 4.3 guard-config.json 适配 prompt {#guard-config-onboarding}

```
【任务】根据当前项目实际情况，配置 docs/egv-std/project-harness/guard-config.json 中的受保护子目录列表与测试命令（test.command）。

【执行前必读】
1. 先完整读取 guard-config.template.json（发布模板）与 guard-config.json（项目实例，若已存在）（默认 protected_subdirs 为空数组）
2. 再扫描当前项目实际目录结构（ls -la / tree），识别根目录下的直接子目录

【向人类确认清单】（逐项询问，等待答复）
Q1: 项目根目录下有哪些直接子目录？（AI 列出扫描到的目录供人类确认）
Q2: 哪些子目录需要设置为"受保护"？（AI 禁止在这些目录下自动创建新目录；如 frontend、backend、services；不需要则填"无"）
Q3: 选择理由？（如"frontend 和 backend 由不同团队维护"、"services/ 下各服务目录由服务 owner 管控"）
Q4: 项目测试技术栈是否为 pytest？（非 pytest 项目须提供完整测试命令，AI 按 JSON 字符串数组写入 test.command，如 ["npm", "test"]；配置后交付闸口第 2 步改用该命令，pytest-cov 覆盖率门槛不再适用，由项目命令自行保证）

【配置规则】
- 以 guard-config.template.json 键全集为准修改各键（protected_subdirs、test.command、project_type、e2e、coverage 等；test.command 仅非 pytest 项目需要）
- test.command 为 JSON 字符串数组，按元素直接执行（避免 shell 引号/注入问题）；未配置时闸口默认 pytest tests/ + coverage 门槛
- 默认值为空数组 []（仅启用顶层拦截，不启用二级目录拦截）
- 每个元素必须是仓库根目录下的直接子目录名（不含斜杠）
- project_type 按场景表填写（greenfield/brownfield）；brownfield 影响交付闸口对 SI-03 的降级口径
- 配置完成后，AI 执行一次冒烟验证：
  ```bash
  echo '{"tool_name":"Bash","tool_input":{"command":"mkdir __probe__"}}' | bash docs/egv-std/scripts/hook-guard-top-level.sh
  # 预期结果：exit=2（顶层写入拦截）
  
  # 若配置了受保护子目录 frontend：
  echo '{"tool_name":"Bash","tool_input":{"command":"mkdir frontend/__probe__"}}' | bash docs/egv-std/scripts/hook-guard-top-level.sh
  # 预期结果：exit=2（二级目录写入拦截）
```

- 填充完成后，向人类展示配置摘要，等待确认后写入

```

---

### 5. 哪些不能改（org-harness 只读清单） {#readonly-org-harness}

> `org-harness/` 内为组织级规则**唯一规范源**，项目侧**只读**，修改走组织发布闭环（#release）。

| 文件 | 作用 | 项目侧可改性 |
|---|---|---|
| `org-harness/AGENTS.md` | 统一规范源：组织意图清单 + 角色能力矩阵 | **只读** |
| `org-harness/tdd-spec.md` | TDD 细则 | **只读** |
| `org-harness/harness-rules.md` | Harness 引擎规则体系 | **只读** |
| `org-harness/evidence-policy.md` | 取证工件策略 | **只读** |
| `org-harness/exception-workflow.md` | 例外审批流程 | **只读** |
| `org-harness/plan-spec.md` | SDD plan 阶段细则 | **只读** |
| `org-harness/agent-comm.md` | 多 Agent 通信协议 | **只读** |
| `org-harness/agent-shell.md` | Shell 准入白/黑名单 | **只读** |
| `org-harness/agent-capability-rules.md` | 能力权限矩阵细则 | **只读** |
| `org-harness/templates-test/` | tests 五层 README 模板库 | **只读**（项目侧复制后可在模板后追加，不可改写模板内容） |
| `doc-std/` | PRD/SAD/FDS 统一模版（PRD模版.md、SAD模版.md、FDS模版.md） | **只读** |
| `skills/` | 组织标准 Skill（intent-restore-forensic，指针注入式分发） | **只读** |
| `.cursor/rules/egv-std.mdc` | Cursor 动作→必读查表模板（派生自 project-baseline #action-triggers） | **只读** |
| `scripts/` | 脚本规范源 | **只读**（项目侧不复制，原位执行包内路径） |
| `.claude/settings.json` | Claude Code L2 配置模板 | **只读**（项目侧按第 4 步合并且不覆盖已有键） |
| `.codex/hooks.json` | Codex CLI L2 配置模板（v1.23 起） | **只读**（项目侧按步骤 4b 合并且不覆盖已有键） |
| `org-onboarding.md` | 本文件（接入 SOP） | **只读** |
| `agent-adaptation.md` | 多 agent 规则分发映射 | **只读** |

---

## 第二部分：面向管理方——如何借助 AI 管理和迭代本包 {#admin-guide}

> 本节面向**组织规则包的管理员/维护者**。说明如何借助 AI 系统化地管理、更新、发布组织交付包。

### 1. 日常维护：AI 更新包的规范流程 {#ai-update-workflow}

> 任何对组织包的修改，须由 AI 按以下流程执行。AI 接收到变更请求后，自动按序执行，每步完成后简要报告。

#### 流程 1：接收变更请求 → 影响分析 {#admin-step-1}
```

【AI 执行】

1. 识别变更类型：
   - 意图级修改（如新增/删除组织意图）→ 升主版本，触发全组织通知
   - 细则级修改（如补充规则说明、修正路径）→ 升次版本
2. 影响分析（grep 全包引用）：
   - 修改的文件是否被其他文件 ref: 引用？
   - 是否涉及锚点 {#anchor} 的增删改？
   - 是否涉及路径变更？
3. 生成影响清单，报人类确认

```

#### 流程 2：修改规范源 {#admin-step-2}
```

【AI 执行】只修改 docs/egv-std/ 内的规范源文件

```

- **先改源、后同步实例**：只修改包内规范源
- **锚点保护**：不得删除、重命名 `{#anchor}`；标题文案可润色但锚点必须原样保留
- **包内自足**：包内文件禁止引用包外路径

#### 流程 3：同步根实例 {#admin-step-3}
```

【AI 执行】将包内变更同步到组织仓库根实例

```

- 组织仓库根实例（AGENTS.md / scripts/）由同步流程 `! cp` 字节级复制
- `test_egv_std_sync.py` 强制逐字节一致

#### 流程 4：全包一致性校验 {#admin-step-4}
```

【AI 执行】运行回归测试，确认无漂移

```

- **静态完整性校验（SI）**：`bash docs/egv-std/scripts/verify-instruction-files.sh`
  - 8 项全部通过（允许 SI-06 WARN）
- **同步测试**：`bash docs/egv-std/scripts/run-unit-tests.sh`
  - test_egv_std_sync.py：规范源 ↔ 根实例字节一致
  - test_templates_sync.py：tests 五层 README 实例以模板为前缀
  - test_hook_guard_top_level.py：Claude 薄壳拦截逻辑正确
  - test_guard_core.py / test_hook_protocol_codex_contract.py / test_hook_guard_codex_integration.py：规则引擎与 Codex 薄壳拦截逻辑正确
- **指针校验**：grep 审计全包 `ref:` 指针，确认零失效
- **hook 冒烟验证**：`echo '{"tool_name":"Bash","tool_input":{"command":"mkdir __probe__"}}' | bash docs/egv-std/scripts/hook-guard-top-level.sh` → 预期 exit=2
- **Codex hook 冒烟验证**：`echo '{"tool_name":"Bash","tool_input":{"command":"mkdir __probe__"}}' | python docs/egv-std/scripts/hook-guard-codex.py` → 预期 exit=0 且 stdout 为 JSON decision:block

#### 流程 5：升版 + 变更摘要 {#admin-step-5}
```

【AI 执行】在修改文件首行下方追加变更行

```

- 格式：`> 变更 YYYY-MM-DD：摘要`
- 意图级修改升主版本，细则级升次版本
- 变更摘要同步更新至 `docs/指令文件/指令文件触发验证测试用例.md` 三-I 记录

#### 流程 6：发布通知 {#admin-step-6}
```

【人工执行】管理方发布通知，各项目按【使用方：版本同步流程】执行更新

```

- 组织统一发布（如内部仓库 tag/通知）
- 发布内容：升版 + 变更摘要 + 各项目同步跟进清单

---

### 2. 版本管理 {#versioning}

1. **版本号规则**：每份载体文件首行标题携带版本号（格式 `v主.次`）；细则级修改升次版本，意图级修改升主版本并触发全组织通知
2. **变更记录**：每次升版在文件首行下方追加一行变更日期与摘要（季度评审时归档）
3. **源与实例**：`docs/egv-std/` 内为唯一规范源；根目录 `AGENTS.md` 与 `scripts/` 为同步实例（由 `tests/unit/scripts/test_egv_std_sync.py` 强制逐字节一致），不得就地修改；修改一律先改包内规范源，再同步实例
4. **项目侧不可修改**：各项目仓库**不得**修改版本号行；本地裁剪只允许在 project-baseline.md 的指定小节内进行

---

### 3. 评审与发布闭环 {#release}

1. **季度评审**（与 AGENTS.md 头注一致）：评审范围 = 全部载体文件 + 各项目例外记录（exception-workflow.md #audit）+ BE 用例批量重跑结果（指令文件触发验证测试用例.md）
2. **评审产出**：升版 + 变更摘要 + **跟进清单**（各项目须在某个时间内同步新版本，责任人为各仓库 owner）
3. **同步方式**：组织统一发布（如内部仓库 tag/通知），各项目按【使用方：版本同步流程】执行更新；替换后必须重跑 SI 校验确认基线无损
4. **跟进核验**：下季度评审时首先核验上期跟进清单完成率，未同步项目列入例外记录

---

### 4. 使用方：版本同步流程（各项目收到通知后执行） {#user-sync}

> 当组织发布新版本后，各项目（使用方）按以下流程同步更新。
```

【AI 执行·收到组织更新通知后】

1. 确认通知中的新版本号与当前项目版本号对比
2. 备份当前 docs/egv-std/（可选，推荐 git 提交当前状态）
3. 按【第一部分：一键继承指令】步骤 1~5 重新执行（brownfield 模式）
   - 注意：brownfield 追加模式不会覆盖已有内容，只会追加新的组织基线
   - project-harness/ 内的本地裁剪会保留（因为 brownfield 只追加根契约，不覆盖 project-harness/）
4. 检查 project-harness/ 是否需要因新版本而调整：
   - 读取新版本 org-onboarding.md 的变更摘要
   - 若新版本新增/修改了 project-harness 相关字段的默认值，确认是否需要同步到本地 project-harness/
5. 运行 SI 校验确认基线无损
6. 报告同步完成

```

---

### 5. 多 Agent 环境适配 {#multi-agent}

各开发环境使用的 AI coding agent（Claude Code / Cursor / Cline / Codex 等）的规则分发映射与 L2 承载等价物见 `docs/egv-std/agent-adaptation.md`，该文件与本 SOP 同步升版。

**执行入口**：AI 执行继承 SOP 第 6 步（多 agent 分发）时读取该文件；季度评审发布时由人类核对其内容与 AGENTS.md 无漂移。
```
