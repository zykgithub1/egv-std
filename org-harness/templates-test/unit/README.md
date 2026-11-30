# tests/unit/ 单元测试层

## 职责
单模块、单函数粒度的测试，任何代码变更的强制配套层（tdd-spec.md #rules）。

## 规范
- 目录结构与 src/ 一一映射；脚本类项目与 scripts/ 一一映射（如 tests/unit/scripts/）；
- 必须包含正向、边界、异常断言；先红后绿（TDD 纪律）；
- 外部依赖必须 mock/stub，保证单测可离线快速执行。
