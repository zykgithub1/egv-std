# agent-capability-rules.md Agent能力矩阵细则（v1.1）
> 变更 2026-09-29：迁入组织交付包 docs/egv-std/ 新布局，文件内路径引用同步更新。
> 载体指针：ref:./docs/egv-std/org-harness/agent-capability-rules.md#matrix-rules

## 矩阵权限细则 {#matrix-rules}
1. 所有Agent默认最小权限原则；未显式允许的操作一律禁止。
2. 读权限默认优先开放；写权限严格限定白名单路径。
3. 任何文件黑名单内的文件，Agent禁止编辑、删除。
4. shell命令执行遵循 agent-shell.md 白名单；不在白名单命令必须走例外审批。

## 权限越权处理 {#violation-handle}
Agent检测到越权操作：终止动作，上报违规，生成取证告警。

## 角色变更流程 {#role-change}
新增/修改Agent角色，需要团队评审，同步更新 AGENTS.md。
