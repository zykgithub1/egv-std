# templates-test/ 组织级 tests 分层 README 模板库

> 本目录是 tests 五层 README 的**唯一规范源**（project-harness/folder-convention.md #structure），随 org-onboarding.md #release 升版。

## 维护规则
1. 只允许修改本目录模板；修改后须同步本仓库 `tests/<层>/README.md` 实例，并由 `tests/unit/scripts/test_templates_sync.py` 校验（实例必须以模板内容为前缀）。
2. 项目侧定制只允许以**追加小节**方式写在实例的模板内容之后（参照本仓库 `tests/e2e/README.md` 的"本项目现状"节），不得改写模板内容；否则同步校验按漂移处理。
3. ``sync-test/`` 为模板同步测试模板（test_templates_sync.py），由 onboarding 步骤 5 复制到项目 ``tests/unit/scripts/``；其变更须随发布通知要求已接入项目同步实例。

## 分发
新仓库首次落位某层时，由 AI 将对应模板复制为 `tests/<层>/README.md`（org-onboarding.md #onboarding 第 3 步），禁止自行撰写。
