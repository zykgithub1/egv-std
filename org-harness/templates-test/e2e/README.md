# tests/e2e/ 端到端测试层

## 职责
关键业务链路的端到端验证（从入口到落库/出账的全链路）。

## 何时必须建用例
- 核心业务链路（如订单、支付、结算）变更；
- 交付前（delivery 前置条件，见 harness-rules.md §2.7）。

## 规范
- E2E 用例必须含前置、编号步骤、断言句；
- 运行前提：E2E 用例校验器与交付闸口脚本要求 Python ≥ 3.10（经 uv 启动时自动满足）。
- E2E 失败 = 阻断交付（harness-rules.md §2.6 test_failure_action）。
