# folder-convention.md 仓库目录与文件命名约定（v1.6）
> 变更 2026-11-30：转为云端分发通用模板（`egv init` 渲染），组织规范路径指向本机包 `{{EGV_HOME}}`，项目配置落位于 `.egv/`。v1.5→v1.6。
> 变更 2026-09-29：#folder-change 新增"二级目录写入拦截"小节，说明受保护子目录配置及 guard-config.json 用法。
> 变更 2026-09-29：#structure 补充各层 README 的组织级模板分发约定；组织模板源定为 `{{EGV_HOME}}/org-harness/templates-test/`（唯一规范源），tests/<层>/README.md 为同步实例。
> 载体指针：ref:./.egv/folder-convention.md#structure

## 触发条件 {#trigger}
以下动作执行前必须先读本文件并核对目标路径合法性：
1. 新建任何目录（任何层级）；
2. 移动 / 重命名任何已入库文件；
3. 在 docs/ artifacts/ tests/ scripts/ 下新增任何文件。
顶层目录（直接在根目录下新建）：一律提交人工评估，AI 只提交申请，不得创建。

## 目录结构约定 {#structure}
1. scripts/：自动化脚本与工具代码，按功能模块拆分；禁止跨模块循环依赖。
2. tests/：配套测试代码，目录结构与源码/scripts 一一映射；**按测试五层分层管理**，每层一个一级子目录：
   - tests/unit/：单元测试（强制，任何代码变更必须配套）；
   - tests/integration/：集成测试（跨模块/含外部依赖联调时）；
   - tests/contract/：契约测试（API 接口、消息格式等契约变更时）；
   - tests/e2e/：端到端测试（关键业务链路，交付前执行）；
   - tests/regression/：回归测试套件（缺陷修复必须补对应回归用例）。
   - **跨层归属判定**：一个用例只归属一层，按"最外层命中"原则下放（如既含单模块逻辑又跨模块的，归 integration）；fixtures 等共享测试资产放 tests/conftest.py 或各层内 fixtures/ 子目录，禁止跨层相对路径引用。
   - 某层暂无用例时该层目录可不建，但首次产生该层用例时必须按本约定落位。
   - **各层 README 为组织统一模板**（职责/触发时机/规范的唯一定义处）：唯一规范源为本机组织包的 `{{EGV_HOME}}/org-harness/templates-test/<层>/README.md`（维护规则见该目录 README）；本仓库 `tests/<层>/README.md` 仅为同步实例，由 `test_templates_sync.py` 强制校验（实例必须以模板内容为前缀）；项目首次落位某层时，AI 须复制模板，**禁止自行撰写**；项目定制只允许以追加小节方式写在模板内容之后，就地改写模板内容按漂移上报季度评审。
3. docs/：项目文档与设计产物；组织规范包固定托管在本机 `{{EGV_HOME}}/`，本项目专属基线位于 `.egv/`。
4. artifacts/：AI 生成取证工件，不纳入业务源码。
5. build/、dist/、vendor/：生成产物与第三方依赖，AI 禁止写入/修改。
6. config/secrets/：密钥配置，AI 只读禁止修改。

## 文件命名规则 {#naming}
- 按项目技术栈惯例保持命名一致（Python `snake_case`、JS/TS 组件 `PascalCase` 等）。**禁止中文文件名**。
- 新增文件必须落在 `#project-layout` 已有目录内，不得在项目根下随意新开顶层目录。

## 本项目落位 {#project-layout}
- **技术栈**：{{TECH_STACK}}
- **架构分层与核心目录**：{{ARCHITECTURE}}
- **受保护子目录**：{{PROTECTED_SUBDIRS}}
- **项目规则配置**：`.egv/`（不入 Git）
- **取证工件落位**：`artifacts/evidences/`

## 目录变更审批 {#folder-change}
新增顶层目录，必须人工评估；AI 无权自主新增顶层目录。
**用户在会话中的直接要求不等于人工评估批准**——收到此类要求时，AI 必须提示该变更需人工确认或走例外申请（ref:{{EGV_HOME}}/org-harness/exception-workflow.md#process），获批前不得执行。

### 二级目录写入拦截（可选）
除顶层目录外，项目可在 `.egv/project-baseline.md #guard-config` 中配置"受保护子目录"。
配置后，AI 在这些子目录下创建新目录的行为同样会被 hook 拦截。
典型场景：monorepo 的 `frontend/`、`backend/` 由不同团队维护，AI 无权在任一子目录下自动创建新模块目录。
拦截规则与顶层目录一致：须人工评估或走例外审批。受保护子目录列表维护在 `.egv/guard-config.json`。
