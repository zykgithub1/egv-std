# agent-shell.md（v1.3） Agent Shell 命令白名单
> 变更 2026-10-14：#allowlist 新增文本诊断工具 unicode-normalize.py（富文本 Unicode 归一化），供 Edit 匹配失败时排查调用。v1.2→v1.3。
> 变更 2026-09-29：静态校验与脚本入口改为包内原位路径（项目侧不再复制根 scripts/）。
> 变更 2026-09-29：迁入组织交付包 docs/egv-std/ 新布局，文件内路径引用同步更新。
> 载体指针：ref:./docs/egv-std/org-harness/agent-shell.md#allowlist
> 承接 AGENTS.md #shell-rules 与 agent-capability-rules.md 规则 4：清单内命令可直接执行；清单外命令必须走例外审批（ref:./docs/egv-std/org-harness/exception-workflow.md#process）。

## 白名单（允许直接执行） {#allowlist}

### 测试与覆盖率
- `uv run pytest ...`（含一切参数变体）
- `uv run coverage run/report ...`

### 代码质量
- `uv run ruff check ...` / `uv run ruff format ...`
- `npx tsc` / `npx eslint` / `npx prettier`（前端项目适用）
- `bash docs/egv-std/scripts/verify-instruction-files.sh`（组织包静态校验入口）

### git 只读操作
- `git status` / `git diff` / `git log` / `git show` / `git branch --show-current`

### 项目脚本入口
- `bash docs/egv-std/scripts/*.sh`（仅限组织交付包 scripts/ 目录内已有脚本，禁止现场拼写未入库脚本）

### 文本诊断与修复工具 {#unicode-normalize}
- `uv run python docs/egv-std/scripts/unicode-normalize.py <scan|apply> < 目标文件`

**解决什么问题**：从 Word / 飞书 / Notion / WPS / 网页 DOM 复制或导出的 Markdown 常携带富文本排版语义元数据（全角空格 U+3000、零宽字符、软连字符、双向文本控制符、印刷体标点等）。这些字符肉眼不可见或形似常规字符，会导致 Edit 报 `String to replace not found`，或编辑后出现渲染异常。

**何时调用**：
1. Edit 替换失败、但目标文本"看起来完全一致" → 先 `scan` 定位问题字符；
2. 整篇文档来自富文本粘贴/导入、需先归一化再编辑 → `scan` 确认存在后 `apply`。

**用法**：
```bash
# scan：只报告不修改。输出每行：字符位置\t码点\t字符名\t字符
uv run python docs/egv-std/scripts/unicode-normalize.py scan < docs/foo.md
# apply：NFC 归一化 + 空白符统一为半角 + 删除零宽/控制字符 + 印刷标点转 ASCII；结果输出到 stdout
uv run python docs/egv-std/scripts/unicode-normalize.py apply < docs/foo.md > docs/foo.md.normalized
```
Windows PowerShell 不支持 `<` 输入重定向，改用管道：`Get-Content docs/foo.md -Raw | uv run python docs/egv-std/scripts/unicode-normalize.py scan`。

**执行纪律**：
- `apply` 会改变文本语义（全角空格→半角、中文弯引号→直引号、破折号/省略号→ASCII 等价物），属可预期归一化；**写回前必须 diff 确认**，且只用于文档/文本类文件，禁止对含刻意 Unicode 语义的源码或测试直接 apply；
- 工具只做 stdin→stdout 管道处理，不原地改文件；确认结果后整文件覆盖写回（Write），再重新执行 Edit；
- 写回后重新 `scan` 应无输出（问题字符清零），作为闭环校验。

## 黑名单（禁止执行，命中即拒绝并上报违规） {#denylist}

- 文件删除：`rm -rf`、`del`、`Remove-Item`、`rd /s`
- 权限修改：`chmod`、`chown`、`icacls`、`takeown`
- 网络外发：`curl` / `wget` / `Invoke-WebRequest` 向外部地址；`ssh` / `scp` 出站
- 危险系统调用：`exec` / `eval` 执行动态拼接字符串
- 包管理全局安装：`pip install`（全局）、`npm install -g`

## 例外审批衔接 {#exception}

- 白名单外命令：AI 必须停止执行，生成例外申请（违反意图/原因/风险/有效期），人工审批通过后方可执行**单次**命令。
- 例外记录存入 artifacts/evidences/exceptions/（ref:./docs/egv-std/org-harness/exception-workflow.md#process）。
- 同一命令被多次申请例外，应季度复盘时评审增补进白名单，而非长期依赖例外。

## 变更流程 {#change}

白名单/黑名单变更需团队评审；变更后同步核对 AGENTS.md #shell-rules 摘要表述与本文件一致。
