# SecMind 产品文档

> 产品方向：安全智能体能力底座 — SKILL、MCP、Tools、Knowledge。

## 文档索引

| 文档 | 内容 |
|---|---|
| [SEC-MIND-CHARTER.md](SEC-MIND-CHARTER.md) | SecMind 新定位、能力模型、攻防配对与路线图 |
| [CAPABILITY-CONTRACT.md](CAPABILITY-CONTRACT.md) | SKILL / MCP / Tools / Knowledge 的统一能力契约 |
| [CAPABILITY-CONTRACT-IMPLEMENTATION.md](CAPABILITY-CONTRACT-IMPLEMENTATION.md) | 能力契约的首个代码实现、当前覆盖与局限 |
| [CAPABILITY-INVENTORY.md](CAPABILITY-INVENTORY.md) | 152 个能力的 Red / Blue / Purple / Governance、状态与风险分类 |
| [DEFENSE-GAP-ANALYSIS.md](DEFENSE-GAP-ANALYSIS.md) | 防御侧缺口、P0 完成状态与后续配对计划 |
| [MCP-AUDIT-AND-PERMISSIONS.md](MCP-AUDIT-AND-PERMISSIONS.md) | 首个 MCP Server 的权限、调用方、审计与验证模型 |
| [../USER-GUIDE-v0.5.12-alpha.md](../USER-GUIDE-v0.5.12-alpha.md) | v0.5.12-alpha 审批身份绑定、离线验签与只读交付使用手册 |
| [../QUICKSTART-v0.5.12-alpha.md](../QUICKSTART-v0.5.12-alpha.md) | v0.5.12-alpha 审批身份绑定与只读交付快速开始 |
| [../releases/RELEASE-v0.5.12-alpha.md](../releases/RELEASE-v0.5.12-alpha.md) | v0.5.12-alpha 发布说明 |
| [../USER-GUIDE-v0.5.11-alpha.md](../USER-GUIDE-v0.5.11-alpha.md) | v0.5.11-alpha 续期审批、签名审计导出与报告只读使用手册 |
| [../QUICKSTART-v0.5.11-alpha.md](../QUICKSTART-v0.5.11-alpha.md) | v0.5.11-alpha 续期审批与签名审计快速开始 |
| [../releases/RELEASE-v0.5.11-alpha.md](../releases/RELEASE-v0.5.11-alpha.md) | v0.5.11-alpha 发布说明 |
| [../USER-GUIDE-v0.5.10-alpha.md](../USER-GUIDE-v0.5.10-alpha.md) | v0.5.10-alpha 授权续期、审计导出与报告边界使用手册 |
| [../QUICKSTART-v0.5.10-alpha.md](../QUICKSTART-v0.5.10-alpha.md) | v0.5.10-alpha 授权续期与审计导出快速开始 |
| [../releases/RELEASE-v0.5.10-alpha.md](../releases/RELEASE-v0.5.10-alpha.md) | v0.5.10-alpha 发布说明 |
| [../USER-GUIDE-v0.5.9-alpha.md](../USER-GUIDE-v0.5.9-alpha.md) | v0.5.9-alpha 授权可观测使用手册 |
| [../QUICKSTART-v0.5.9-alpha.md](../QUICKSTART-v0.5.9-alpha.md) | v0.5.9-alpha 授权可观测快速开始 |
| [../releases/RELEASE-v0.5.9-alpha.md](../releases/RELEASE-v0.5.9-alpha.md) | v0.5.9-alpha 发布说明 |
| [../USER-GUIDE-v0.5.8-alpha.md](../USER-GUIDE-v0.5.8-alpha.md) | v0.5.8-alpha 授权生命周期使用手册 |
| [../QUICKSTART-v0.5.8-alpha.md](../QUICKSTART-v0.5.8-alpha.md) | v0.5.8-alpha 授权生命周期快速开始 |
| [../releases/RELEASE-v0.5.8-alpha.md](../releases/RELEASE-v0.5.8-alpha.md) | v0.5.8-alpha 发布说明 |
| [../USER-GUIDE-v0.5.7-alpha.md](../USER-GUIDE-v0.5.7-alpha.md) | v0.5.7-alpha 侧边栏与人文化 Web UI 使用手册 |
| [../QUICKSTART-v0.5.7-alpha.md](../QUICKSTART-v0.5.7-alpha.md) | v0.5.7-alpha 端到端快速开始 |
| [../releases/RELEASE-v0.5.7-alpha.md](../releases/RELEASE-v0.5.7-alpha.md) | v0.5.7-alpha 发布说明 |
| [../USER-GUIDE-v0.5.6-alpha.md](../USER-GUIDE-v0.5.6-alpha.md) | v0.5.6-alpha 覆盖率任务与证据失败闭环使用手册 |
| [../QUICKSTART-v0.5.6-alpha.md](../QUICKSTART-v0.5.6-alpha.md) | v0.5.6-alpha 端到端快速开始 |
| [WEB-UI-STATUS.md](WEB-UI-STATUS.md) | v0.5.7-alpha Web UI 范围、页面/API、安全边界与验收状态 |
| [../releases/RELEASE-v0.5.6-alpha.md](../releases/RELEASE-v0.5.6-alpha.md) | v0.5.6-alpha 发布说明 |
| [../QUICKSTART-v0.5.5-alpha.md](../QUICKSTART-v0.5.5-alpha.md) | v0.5.5-alpha 端到端快速开始 |
| [WEB-UI-STATUS.md](WEB-UI-STATUS.md) | v0.5.5-alpha Web UI 范围、页面/API、安全边界与验收契约 |
| [../releases/RELEASE-v0.5.5-alpha.md](../releases/RELEASE-v0.5.5-alpha.md) | v0.5.5-alpha 发布说明 |
| [../USER-GUIDE-v0.5.4-alpha.md](../USER-GUIDE-v0.5.4-alpha.md) | v0.5.4-alpha Web UI 批量上传、报告列表/下载、ZIP 交付与全阶段验证使用手册 |
| [../QUICKSTART-v0.5.4-alpha.md](../QUICKSTART-v0.5.4-alpha.md) | v0.5.4-alpha Web UI 端到端快速开始 |
| [../releases/RELEASE-v0.5.4-alpha.md](../releases/RELEASE-v0.5.4-alpha.md) | v0.5.4-alpha 发布说明 |
| [../USER-GUIDE-v0.5.3-alpha.md](../USER-GUIDE-v0.5.3-alpha.md) | v0.5.3-alpha Web UI 策略、复测、上传、下载与 fake model 验证使用手册 |
| [../QUICKSTART-v0.5.3-alpha.md](../QUICKSTART-v0.5.3-alpha.md) | v0.5.3-alpha Web UI 端到端快速开始 |
| [../releases/RELEASE-v0.5.3-alpha.md](../releases/RELEASE-v0.5.3-alpha.md) | v0.5.3-alpha 发布说明 |
| [../USER-GUIDE-v0.5.2-alpha.md](../USER-GUIDE-v0.5.2-alpha.md) | v0.5.2-alpha Web UI 中英文切换产品使用手册 |
| [../QUICKSTART-v0.5.2-alpha.md](../QUICKSTART-v0.5.2-alpha.md) | v0.5.2-alpha Web UI 中英文切换快速开始 |
| [../releases/RELEASE-v0.5.2-alpha.md](../releases/RELEASE-v0.5.2-alpha.md) | v0.5.2-alpha 发布说明 |
| [../USER-GUIDE-v0.5.1-alpha.md](../USER-GUIDE-v0.5.1-alpha.md) | v0.5.1-alpha Web UI 产品使用手册 |
| [../QUICKSTART-v0.5.1-alpha.md](../QUICKSTART-v0.5.1-alpha.md) | v0.5.1-alpha Web UI 快速开始 |
| [../releases/RELEASE-v0.5.1-alpha.md](../releases/RELEASE-v0.5.1-alpha.md) | v0.5.1-alpha 发布说明 |
| [../USER-GUIDE-v0.5.0-alpha.md](../USER-GUIDE-v0.5.0-alpha.md) | v0.5.0-alpha CLI 产品使用手册 |
| [PRODUCT-POSITIONING.md](PRODUCT-POSITIONING.md) | 产品定位、核心用户、价值边界 |
| [PRODUCT-CONTRACT.md](PRODUCT-CONTRACT.md) | 输入输出、项目结构、流程与验收 |
| [PTES-DJCP-PROCESS-MAP.md](PTES-DJCP-PROCESS-MAP.md) | PTES 与等级保护测评流程映射 |
| [ARTIFACT-CONTRACT.md](ARTIFACT-CONTRACT.md) | 每阶段产物与证据格式 |
| [PRODUCT-ROADMAP.md](PRODUCT-ROADMAP.md) | 全流程工作台路线图 |
| [ALPHA-SPRINT-PLAN.md](ALPHA-SPRINT-PLAN.md) | v0.5.0-alpha 任务包、并行执行与三次反思协议 |
| [CYBERGYM-MODULE-STATUS.md](CYBERGYM-MODULE-STATUS.md) | CyberGym 漏洞验证模块状态 |
| [SKILL-PHASE-MATRIX.md](SKILL-PHASE-MATRIX.md) | 139 个 SKILL 到流程阶段的映射 |
| [WORKBENCH-MVP-STATUS.md](WORKBENCH-MVP-STATUS.md) | 全流程工作台实施状态与当前 Alpha 基线 |

## 核心定位

> SecMind 是安全智能体的能力底座，提供可验证、可审计、可组合的 SKILL、MCP、Tools 和 Knowledge。它以 PTES 作为国际技术测试流程框架，以等级保护测评作为国内流程与证据框架，把信息收集、资产测绘、威胁建模、漏洞验证、利用验证、后渗透影响验证、证据归档、报告交付和整改复测组织成一个可执行、可审计、可复现的闭环。

CyberGym / PoC 复现能力保留为 **漏洞验证模块**，不再作为产品总定位。

## 当前 SecMind 闭环状态

| 指标 | 当前值 |
|---|---:|
| 能力总数 | 152 |
| Red / Blue / Purple / Governance | 96 / 20 / 28 / 8 |
| 契约完整的 P0 防御技能 | 4 |
| 导入但契约未复核的技能 | 148 |

已完成的 P0 防御技能：

- `web-appsec-hardening`
- `api-abuse-detection`
- `network-detection-engineering`
- `identity-governance-hardening`

首个 MCP Registry 已具备输入/输出 Schema、只读工具注解、工具允许列表、调用方标识、审计记录和可选 JSONL 审计持久化。
