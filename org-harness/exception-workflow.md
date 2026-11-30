# exception-workflow.md 规则例外审批流程（v1.3）

> 变更 2026-10-20：「例外审计」小节补 {#audit} 显式锚点（修复 org-onboarding #release 的悬空引用，G06）。v1.2→v1.3。
> 变更 2026-09-29：迁入组织交付包 docs/egv-std/ 新布局，文件内路径引用同步更新。
> 载体指针：ref:./docs/egv-std/org-harness/exception-workflow.md#process

## 例外申请流程 {#process}

1. AI识别任务将违反CLAUDE.md/AGENTS.md顶层任意一条规则 → 自动暂停任务，生成例外申请单。
2. 申请单必须写明：违反哪条意图、原因、风险、有效期。
3. 提交人工审批人；审批通过后AI方可继续执行任务。
4. 例外仅针对本次任务；不可复用至其他需求。
5. 所有例外申请与审批记录，存入 artifacts/evidences/exceptions/。

## 可申请例外场景清单

示例：紧急hotfix临时跳过TDD、遗留系统无法适配目录结构等。

## 拒绝例外

审批驳回时，AI必须回到原始合规路径，不得继续违规操作。

## 例外审计 {#audit}

季度复盘所有例外记录，评估是否需要更新顶层CLAUDE.md/AGENTS.md或细则规范。
复盘流程按 org-onboarding.md #release 执行：例外记录 → 评审决策 → 载体文件升版 → 发布跟进清单 → 下期核验跟进完成率，形成闭环。
