# Skill 基础模版

| 版本 | 日期 | 作者 | 变更描述 |
| --- | --- | --- | --- |
| V1.0 | 2026.07.08 | 吴小许 | 初始版本 |
| V1.1 | 2026-10-20 | 吴小许 | 对齐拆解手册 Step6：frontmatter 与字段表新增 triggers/forbidden_scenarios/preprocess_tools/realtime_tool_ids/realtime_tools/token_limit；正文新增「边界与依赖声明」与步骤类型标注约定 |

### 1. Skill 目录结构

```Plaintext
skills/
└── {folder_name}/                 # 使用小写字母和连字符
    ├── SKILL.md                   # 必需：主定义文件
    ├── README.md                  # 可选：详细说明
    ├── scripts/                   # 可选：辅助脚本
    │   ├── __init__.py
    │   └── helper.py
    ├── examples/                  # 可选：示例文件
    │   └── sample.md
    └── references/                # 可选：参考资料
        └── data.json
```

### 2. SKILL.md 格式规范

```Markdown
---
name: Skill 名称
description: Skill 的简短描述（≤200字符）
version: 1.0.0
author: 作者名
keywords: [关键词1, 关键词2]
category: 业务分类
triggers: [可触发场景1, 可触发场景2]
forbidden_scenarios: [禁止越界场景1]
preprocess_tools: [prep-tool-id-1]
realtime_tool_ids: [rt-tool-id-1, rt-tool-id-2]
realtime_tools: 2
token_limit: 4000
---

# Skill 名称

## Overview
使用此 Skill 的场景描述。说明适用的问题类型、输入要求和预期输出。

**Keywords**: 关键词1, 关键词2, 关键词3

## 边界与依赖声明
- **能力边界**：明确 LLM / Skill / Tool 权责；标注禁止越界行为（对应《Skill_Tool 边界划分标准》§3 红线）
- **前置数据底座**：声明本 Skill 仅消费预处理标准化中间数据（preprocess_tools 产出的数据底座）
- **异常降级策略**：超时 / 工具失败 / 数据缺失时的降级与重试口径

## Process

> 步骤执行类型标注约定：每个步骤以【LLM】或【Tool】开头标注执行主体；
> 分支规则、异常重试与输出约束写在步骤内。

### 1. 分析需求
- 理解用户意图
- 确认约束条件
- 识别关键信息

### 2. 执行步骤
- 详细操作说明
- 使用 read_file 加载辅助脚本
- 注意事项和最佳实践

## Tools Required
- `tool_name`: 工具用途说明

## Output Format
输出必须包含以下内容：
- 结果项 1
- 结果项 2

## Examples

### 示例 1：基础场景
**输入**: ...
**输出**: ...

### 示例 2：复杂场景
**输入**: ...
**输出**: ...
```

### 3. Skill 元数据字段规范

| 字段 | 必需 | 类型 | 说明 |
| --- | --- | --- | --- |
| `name` | 是 | string | Skill 显示名称，≤50字符 |
| `description` | 是 | string | 简短描述，≤200字符 |
| `version` | 否 | string | 语义化版本号 |
| `author` | 否 | string | 作者名或组织 |
| `keywords` | 否 | string | 关键词列表，用于匹配用户意图 |
| `category` | 否 | string | 分类标签（业务标签） |
| `triggers` | 条件必需 | list | 可触发场景（Step1 产出；评审时必填） |
| `forbidden_scenarios` | 条件必需 | list | 禁止越界场景（Step1 产出；评审时必填） |
| `preprocess_tools` | 条件必需 | list | 预处理工具依赖 ID 列表（Step4 产出；无预处理依赖填 []） |
| `realtime_tool_ids` | 条件必需 | list | 实时工具依赖 ID 列表（按 ID 去重；Step4 产出） |
| `realtime_tools` | 条件必需 | int | 实时工具数量 = len(realtime_tool_ids) 去重；推荐 ≤3，必须 ≤5 |
| `token_limit` | 否 | int | 单次会话 Token 上限 |

### 4.命名规范速查

| 类型 | 规范 | 示例 | 说明 |
| --- | --- | --- | --- |
| Skill name | 中文/英文 | `设备异常检测`, `Web Research` | 显示名称 |
| Skill folder | 小写连字符 | `device-anomaly-detect` | folder\_name字段，映射到目录 |
| Category | 小写 | `utility`, `manufacturing` | 分类标签 |