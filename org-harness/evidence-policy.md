# evidence-policy.md AI编码取证规范（v1.2）
> 变更 2026-09-29：迁入组织交付包 docs/egv-std/ 新布局，文件内路径引用同步更新。
> 载体指针：ref:./docs/egv-std/org-harness/evidence-policy.md#artifact

## 取证范围 {#scope}
必取证（缺一不可）：
1. 代码 / 脚本 / 测试 / 配置变更；
2. 目录结构变更（新建 / 移动 / 重命名）；
3. 规则与契约文件变更（CLAUDE.md / AGENTS.md / docs/*）；
4. 校验脚本与流水线变更。

免取证：纯文字润色（错别字、措辞、排版），须在交付说明中声明"按 evidence-policy 免取证范围处理"。
判定不清时一律按必取证处理。

## 取证工件要求 {#artifact}
AI执行编码、重构、缺陷修复任务，必须生成以下证据，存入 artifacts/evidences/${task-id}/：
1. 需求拆解摘要
2. TDD测试过程记录（初始失败用例日志）
3. 代码变更diff
4. 架构/目录合规校验结果
5. 风险清单与变更影响范围评估
6. 交付说明（含免取证豁免声明，如适用）

## 违规补救 {#violation-remedy}
发现应取证未取证时，必须按序执行：
1. 立即停止交付；
2. 补建取证工件；
3. 补例外申请（ref:./docs/egv-std/org-harness/exception-workflow.md#process）；
4. 在取证工件中记录违规事实与补救过程。
不得静默补材料后当作未发生。

## 证据生命周期 {#life-cycle}
1. 证据与PR绑定，PR合并后保留；PR关闭可归档。
2. 取证工件不作为源码提交，仅随PR附件/目录留存。
3. 审计Agent负责校验证据完整性；证据缺失标记违规并阻断任务交付（目标态，承载：CI/PR 检查）。

## 证据可读性 {#readability}
证据文件使用Markdown，便于人工评审；禁止无说明原始日志。
