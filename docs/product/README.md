# SecMind 产品文档

> 产品方向：安全智能体能力底座 — SKILL、MCP、Tools、Knowledge。

## 文档索引

| 文档 | 内容 |
|---|---|
| [SEC-MIND-CHARTER.md](SEC-MIND-CHARTER.md) | 定位、范围、能力模型、路线图 |
| [CAPABILITY-CONTRACT.md](CAPABILITY-CONTRACT.md) | 统一能力契约 |
| [CAPABILITY-CONTRACT-IMPLEMENTATION.md](CAPABILITY-CONTRACT-IMPLEMENTATION.md) | 契约实现、覆盖与局限 |
| [TOOLS-LAYER-CONTRACT.md](TOOLS-LAYER-CONTRACT.md) | Tools 层契约与首个工具清单 |
| [CAPABILITY-INVENTORY.md](CAPABILITY-INVENTORY.md) | 153 个能力的轨道、状态与风险统计 |
| [DEFENSE-GAP-ANALYSIS.md](DEFENSE-GAP-ANALYSIS.md) | 防御缺口与攻防配对计划 |
| [MCP-AUDIT-AND-PERMISSIONS.md](MCP-AUDIT-AND-PERMISSIONS.md) | MCP 权限、调用方、审计与验证 |

## 当前闭环状态

| 指标 | 当前值 |
|---|---:|
| 项目版本 | 0.1.0a3 |
| 能力总数 | 153 |
| Red / Blue / Purple / Governance | 96 / 21 / 28 / 8 |
| 契约完整技能 | 9 |
| 导入但契约未复核技能 | 144 |

首个 MCP Registry 已具备输入 / 输出 Schema、只读工具注解、允许列表、调用方标识、审计记录和可选 JSONL 审计持久化，并提供 `dependency_check` 只读工具用于能力图解析与兼容性检查。

Tools 层首个契约清单为 `tool:skill-lint`，当前只声明本地只读质量检查操作，不执行外部安全工具。
