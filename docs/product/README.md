# SecMind 产品文档

> 产品方向：安全智能体能力底座 — SKILL、MCP、Tools、Knowledge。

## 文档索引

| 文档 | 内容 |
|---|---|
| [SEC-MIND-CHARTER.md](SEC-MIND-CHARTER.md) | 定位、范围、能力模型、路线图 |
| [CAPABILITY-CONTRACT.md](CAPABILITY-CONTRACT.md) | 统一能力契约 |
| [CAPABILITY-CONTRACT-IMPLEMENTATION.md](CAPABILITY-CONTRACT-IMPLEMENTATION.md) | 契约实现、覆盖与局限 |
| [KNOWLEDGE-LAYER-CONTRACT.md](KNOWLEDGE-LAYER-CONTRACT.md) | Knowledge 层契约与来源复核 |
| [TOOLS-LAYER-CONTRACT.md](TOOLS-LAYER-CONTRACT.md) | Tools 层契约、只读工具与执行器 |
| [CAPABILITY-INVENTORY.md](CAPABILITY-INVENTORY.md) | 162 个技能的轨道、状态与风险统计 |
| [DEFENSE-GAP-ANALYSIS.md](DEFENSE-GAP-ANALYSIS.md) | 防御缺口与攻防配对计划 |
| [MCP-AUDIT-AND-PERMISSIONS.md](MCP-AUDIT-AND-PERMISSIONS.md) | MCP 权限、能力授权、审计链与验证 |

[0.2.0 接入与五个离线示例](ACCESS-020.md) · [GitHub 发布包](https://github.com/brucesongs/SecMind/releases/tag/v0.2.0)。目录元数据不等于已开放正文。

## 防御验收

[九项只读评审、权限快照比对与知识来源时效](DEFENSE-REVIEWS.md) 提供接入示例和验收边界。知识包新增 `knowledge:agent-memory-boundaries`、`knowledge:release-provenance`。权限快照比对独立于子进程执行器，不读取线上配置。

## 当前闭环状态

| 指标 | 当前值 |
|---|---:|
| 项目版本 | 0.3.0a1 |
| 技能总数 | 162 |
| Red / Blue / Purple / Governance | 96 / 30 / 28 / 8 |
| 契约完整技能 | 31 |
| 导入但契约未复核技能 | 131 |
| Knowledge 知识包 | 9 |
| Tool 清单 | 4 |
| 能力图节点 | 176 |
| MCP 工具 | 16 |

首个 MCP Registry 已具备输入 / 输出 Schema、只读工具注解、MCP 工具允许列表、能力级允许列表、调用方标识、审计记录、JSONL 前向哈希链持久化和能力图兼容性检查。

Knowledge 层提供内部规范包 `knowledge:capability-contract`，以及基于 MCP 规范和 OWASP 指南的防御知识包 `knowledge:mcp-read-scope`。后者帮助区分只读提示与实际可访问的数据范围，不代替部署环境的权限验证。

Tools 层首个可执行工具为 `tool:skill-lint`。执行器只接受声明过的只读清单，进行参数校验并应用超时；它不提供操作系统级沙箱。
