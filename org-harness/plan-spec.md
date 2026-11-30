# plan-spec.md 方案（Plan）阶段细则
> 版本：v1.2（2026-10-20）
> 变更 2026-10-20：触发时点改为「上游 FDS 已冻结」（配合 harness-rules v1.5 新增 §2.2 设计阶段）；§2.2/§2.3 节号引用顺延为 §2.3/§2.4。v1.1→v1.2。
> 变更 2026-09-29：迁入组织交付包 docs/egv-std/ 新布局，文件内路径引用同步更新；补齐版本头。
> 载体指针：ref:./docs/egv-std/org-harness/plan-spec.md#plan-template
> 本文件承接 SDD 中 plan 阶段的产物标准与出口关卡，与 harness-rules.md §2.3 配套使用。

## 适用范围 {#scope}
1. 适用对象：一切进入 development 阶段之前的方案设计工作（新功能、缺陷修复、重构、技术改造）。
2. 触发时点：上游 FDS 已冻结并经人工确认后（harness-rules.md §2.2 设计阶段出口准则），进入 plan 阶段即触发本细则——先读本文件，再动手写方案。

## Plan 文档必填要素 {#plan-template}
方案文档（落盘至 discuss/plans/，命名 `plan-<日期>-<主题>.md`，见 harness-rules.md §2.3 产物归档）必须包含以下小节，缺一不可：

1. **背景与目标**：对应需求文档（discuss/requirements/）的链接；一句话目标；非目标（明确不做什么）。
2. **任务拆解**：子任务列表，每个子任务满足粒度约束（max_task_duration 5 分钟、单次 ≤100 行，见 harness-rules.md §2.4）；标注任务间依赖顺序。
3. **技术方案**：选型及理由；涉及的模块与分层边界（校验是否违反 project-baseline.md #architecture-overview）；接口/数据结构变更（如有，标注契约影响 → 触发契约测试要求）。
4. **测试策略**：按五层声明本方案需覆盖的测试层（unit/integration/contract/e2e/regression）及关键用例思路（正例/反例）；预期覆盖率。
5. **风险与回滚**：主要风险清单；回滚方案；需要例外审批的项（前置列出，走 exception-workflow.md #process）。
6. **验收标准**：可测试的完成定义（与需求验收标准对应）。

## 关卡：plan 未确认，不得开发 {#gate}
- 方案文档必须经**人工确认**（会话内明确回复或通过评审）后，方可进入 development 阶段；
- 未确认即动手写实现代码，视同跳过流程（harness-rules.md §2 流程约束处理）；
- 开发过程中方案发生实质变更（新增子任务/改选型/改接口），必须回更方案文档并重新确认。

## 技能引用 {#skills}
- 需求梳理与方案设计推荐使用 `superpowers:brainstorming`（需求澄清）与 `superpowers:writing-plans`（计划编写）技能完成本模板各小节；
- 技能产物格式与本模板冲突时，以本模板必填要素为准补齐。

## 出口准则（进入 development 前自检）{#self-check}
1. 六要素齐全，无"待定/TBD"（TBD 须走例外审批）；
2. 每个子任务粒度满足 5 分钟/100 行约束；
3. 测试策略已声明五层覆盖决策（某层不覆盖须写明理由）；
4. 已获人工确认（记录确认人与时间于方案文档末尾）。
