# agent-comm.md（v1.1） Agent 通信协议
> 变更 2026-09-29：迁入组织交付包 docs/egv-std/ 新布局，文件内路径引用同步更新。
> 载体指针：ref:./docs/egv-std/org-harness/agent-comm.md#protocol
> 承接 AGENTS.md #comm-protocol。当前项目为单 Agent 模式，本文件是启用多 Agent 编排（test / audit / arch 子 Agent）的预留契约，启用时按本文件执行，无需修改 AGENTS.md。

## 输出信封格式 {#protocol}

子 Agent 所有输出必须结构化，字段如下：

```plaintext
type: result | warning | violation
summary: <一句话结论>
evidence: <证据链接，仓库相对路径，可多个>
details: <必要明细>
```

执行规则：

1. `type=result`：表示任务已正常完成，此时 evidence 必须非空。
2. `type=warning`：任务完成但存在风险，details 必须写明风险与建议。
3. `type=violation`：检测到规则违规或越权操作，主 Agent 收到后**必须终止该任务流转并上报**，不得继续执行。
4. `evidence` 必须指向 artifacts/evidences/ 下的实际工件，禁止空链接或占位路径。

## 日志落盘 {#logging}

所有子 Agent 会话日志写入 `artifacts/evidences/agent-logs/<role>-<task-id>.md`，随取证工件留存与 PR 绑定（ref:./docs/egv-std/org-harness/evidence-policy.md#life-cycle）。

## 启用条件 {#activation}

当前单 Agent 模式下，主 Agent 直接遵循 CLAUDE.md 组织意图；当 AGENTS.md `#agent-roles` 中任一子 Agent 角色被实际启用时，本协议即生效。
