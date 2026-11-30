# TC-DELIVERY-001 交付前交付闸口验收

模块：delivery
优先级：P0
类型：E2E

## 前置条件

- 仓库工作区干净（或仅含本次交付变更）
- 本机已安装 Python 3.11+ 与 pytest；若项目配置了 coverage（guard-config.json），还需安装 pytest-cov
- 当前处于仓库根目录

## 测试步骤

1. 执行 `bash docs/egv-std/scripts/verify-delivery-gate.sh`
2. 应看到输出「交付闸口：全部通过」且退出码为 0
3. 执行 `ls artifacts/evidences/test/coverage.xml` 确认覆盖率工件落位（未配置 coverage 的项目跳过本步，应看到闸口输出跳过 WARN）
4. 应看到闸口输出中覆盖率汇总行显示配置的覆盖率目标达到配置阈值（未配置 coverage 的项目跳过本断言）

## 预期结果

闸口三段链路（SI 校验 → 全量测试含覆盖率门槛 → e2e 用例格式校验）全部通过；
覆盖率报告工件落位 artifacts/evidences/test/。任一项失败即按 §2.8 阻断交付。