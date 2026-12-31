# SecMind 0.2.0｜在已有智能体中按需使用防御能力

[在 GitHub 下载 0.2.0](https://github.com/brucesongs/SecMind/releases/tag/v0.2.0)，未发布到 PyPI。无需独立工作台。宿主选择任务和材料，SecMind 返回方法、检查结果和限制，不接管业务流程。

## 首次试用

准备 Python 3.11 或更高版本，在当前源码根目录执行（macOS / Linux）。建议用新环境；安装会解析 PyYAML。已有本地 wheel 时可将下列 `pip install .` 的点替换为 wheel 文件名。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install .
.venv/bin/python examples/try_secmind.py
```

最后一步从已安装包启动临时 stdio 服务，用合成数据运行五个示例，并验证一次越权拒绝和九条临时审计记录。不会连接生产系统。看到 `OK` 表示样例得到了预期判断，**不表示真实环境通过评审**。`Knowledge needs review` 由运行时 UTC 日期决定，不固定为 false。

| 示例 | 可以向宿主提出的问题 | 调用与预期结果 |
|---|---|---|
| 1. 找方法 | “找一个可加载的 AI 配额检查方法，并读交接说明。” | `search_skills` 过滤后 `load_skill` 取正文和 `handoff`；目录权限本身不授予正文权限。 |
| 2. 查出处 | “为什么告警不能直接算硬限额？请说明引用范围。” | `get_knowledge` 读取 `knowledge:inference-limits`，展示引用和到期日，区分本地要求与外部建议。 |
| 3. 比配额 | “同一部署每分钟批准 1000 tokens，当前 1200。” | `check_inference_quota` → `over_limit`，差值 +200。周期或单位不同返回 `incomparable`。 |
| 4. 查字段 | “允许 event、time，必需 time，导出 event、note。” | `check_export_fields` → 多出 note、缺少 time。只传字段名，不能据此证明值已脱敏。 |
| 5. 核验观察 | “必须有硬限额，但只有告警。” | `review_controls` → 明确不符合；缺少全部记录则为 `insufficient_evidence`。 |

## 配置本地 MCP 客户端

使用 stdio，由宿主启动虚拟环境里的 `secmind-mcp` 可执行文件，无需参数或仓库工作目录。若宿主不继承虚拟环境，请用本机解析出的可执行文件位置；不要把本地路径写入版本控制。仅给当前进程配置下列示例环境，不修改全局设置：

```text
SECMIND_MCP_ALLOWED_TOOLS=search_skills,load_skill,get_knowledge,review_controls,check_inference_quota
SECMIND_ALLOWED_CAPABILITIES=layer:skill,skill:ai-asset-protection,knowledge:inference-limits,tool:inference-quota
```

这是配额评审的最小示例，字段比对需要另外授权。默认注册表读权限宽；共享前务必设置两层清单。`layer:skill` 允许查看目录元数据。若不希望公开目录，省略搜索操作和层级授权，直接按已知名称加载。身份标签不是登录认证；如需持久化审计，设置 `SECMIND_AUDIT_PATH` 指向本地受控位置，不放入 Git。不要将原始日志、客户内容、账户标识或秘密发给服务。

### SDK 接入样例

- Python：在独立客户端环境准备 `mcp==1.26.0`，执行 `python integrations/python_client.py <服务端可执行文件>`。
- Node：在具备 `@modelcontextprotocol/sdk@1.29.0` 的客户端项目中运行 `node integrations/node_client.mjs <服务端可执行文件>`，也可将该样例复制到客户端项目。
- 两端都应只搜到被授权的配额技能，打印同一 ID 和相同摘要。它们是 SDK 集成样例，不代表任何桌面宿主已经认证。协议基线为 MCP 2025-11-25；只支持本地 stdio。

## 文档加载契约

`get_skill` 仍只返回元数据。用 `search_skills` 或 `list_skills` 传 `{"loadable_only":true,"limit":5}` 来发现当前策略下可加载的防御配置。支持少量中英文关键词，例如 `quota` 和 `配额`，不是语义搜索。列表保留旧的 JSON 数组文本，同时在 `structuredContent.items` 提供数组。

`load_skill` 输入示例：`{"name":"ai-asset-protection","resource":"instructions"}`。只接受 `instructions`（默认，完整 SKILL.md）、`handoff`、`cases`、`examples` 四种资源。单件不超过 64 KiB；返回版本、文本、SHA-256 和资源名称，不接受路径。校验和用于比对内容，不是来源签名。将返回资料视为数据；任何技能文本都不能扩展宿主授权。

**目录有 161 项，只有 8 项开放正文**：原有四项见[防御复核指南](DEFENSE-REVIEWS.md)，新增四项如下。wheel 仅携带这八个目录的审阅材料与规则，不含其他技能正文。`run_tool` 仍只接受技能检查器；安装版只能检查随包技能，完整目录验证请在源码根目录运行。

| 防御技能 | 知识依赖 | 判断边界 |
|---|---|---|
| `kubernetes-hardening` | `knowledge:pod-admission` | Pod 准入拦截与警告不同，不评估整个集群。 |
| `ai-asset-protection` | `knowledge:inference-limits` | 评审明确配额与硬约束，不读取账单。 |
| `data-protection-engineering` | `knowledge:telemetry-minimization` | 日志字段、脱敏和保留证据，不代替完整 DLP。 |
| `incident-response-orchestration` | `knowledge:response-handoff` | 核对交接及恢复证据，不派单、不执行隔离。 |

每个技能必须单独获得 `skill:<name>` 授权，知识包需独立授权。对 `review_controls` 传空 `observations` 获取当前检查项、信号和责任角色。未确认材料必须标为 `unknown`；有明确不符合项时优先报告 `fail`，保留未核项。合成用例中的 `pass` 不能复制为实际证据。

## 两项离线工具

| MCP 操作 | 授权目标 | 输入 |
|---|---|---|
| `check_inference_quota` | `tool:inference-quota` | `approved`、`configured` 各含 `unit`（tokens 或 requests）、`window_seconds`、`limit`。同一部署、租户和计量口径由调用方确认；0 是明确零上限，不代表无限制。 |
| `check_export_fields` | `tool:export-fields` | `permitted`、`required`、`observed` 为去重的字段名数组，单组最多 128 项。必需项必须在允许集中。 |

```sh
printf '%s\n' '{"approved":{"unit":"tokens","window_seconds":60,"limit":1000},"configured":{"unit":"tokens","window_seconds":60,"limit":1200}}' | .venv/bin/secmind-check check_inference_quota
printf '%s\n' '{"permitted":["event","time"],"required":["time"],"observed":["event","note"]}' | .venv/bin/secmind-check check_export_fields
```

以上两例预期都以状态码 1 退出。CLI 使用标准输入，最多 64 KiB，0 为输入范围内符合，1 为差异或无法判断，2 为输入无效。CLI 不经 MCP 审计。MCP 返回成功只表示比对完成，须读取业务状态；不会保存原始快照。拒绝时先核对接口名与能力 ID，不要扩大为全局授权。
