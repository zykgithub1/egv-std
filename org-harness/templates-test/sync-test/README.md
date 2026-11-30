# templates-test/sync-test/ 模板同步测试模板

## 职责
本目录模板 `test_templates_sync.py` 由 onboarding 步骤 5 复制到项目 `tests/unit/scripts/`，
校验项目 tests 五层 README 实例与组织模板（`templates-test/<层>/README.md`）保持同步：
实例必须以模板内容为前缀；就地改写模板内容按漂移处理（维护规则见本目录 README.md）。

## 维护规则
- 与五层 README 模板同步升版：本模板变更后须随发布通知要求已接入项目同步实例；
- 仓库根定位采用向上查找 CLAUDE.md，与单测落位深度解耦，项目内移动文件位置无需修改；
- 未懒落位的层自动 skip，不强迫项目提前建齐五层目录。
- 双模式执行：pytest 模式（复制到 tests/unit/scripts/ 纳入常规 pytest）与
  `python test_templates_sync.py` 独立入口（非 pytest 项目由交付闸口自动调用）行为一致；
  修改本模板后两种模式都须回归。