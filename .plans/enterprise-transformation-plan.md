# Hermes Agent 企业级改造：深度代码分析及可执行方案 v2

**日期**: 2026-06-08 | **更新**: 2026-06-08 (代码交叉验证)
**复杂度**: **超大型**（全项目重构，预计 3.5-6.5 个月）[更新: 原估算3-6月]
**目标**: 将开源个人 Agent 改造为企业级多租户 Agent 平台
**协议约束**: 仅支持 OpenAI 兼容协议 + Anthropic Messages 协议

---

## 0. 项目背景与需求

### 0.1 项目来源

本项目基于开源项目 **[Nous Research Hermes Agent](https://github.com/NousResearch/hermes-agent)**（v0.16.0），是一个功能丰富的个人 AI Agent。

在开始本次改造前，已经完成了第一轮删减：
- 浏览器相关插件和工具（browser_use, browserbase, firecrawl browser 等）
- Microsoft Teams 管道插件
- Microsoft Graph 认证和客户端工具
- X 搜索工具
- Google OAuth / Google Code Assist 相关代码
- Gemini / AWS / Azure / Moonshot 适配器
- Onboarding 引导模块
- 浏览器相关的 agent 子模块

### 0.2 改造目标

将此个人 Agent 项目改造为**企业级多租户 Agent 平台**，需满足以下核心要求：

#### 需求 1: 多模型融合

- **Planner-Executor 分离**：高推理模型（如 Claude Opus）负责任务分析、拆解、计划制定；完成后交给 flash 模型（如 Claude Haiku）执行具体步骤
- **按工作流路由模型**：不同工作流使用不同模型，降低 API 使用成本
- **隐式模型切换**：主模型不可用时自动切换到等价备用模型，用户无感知
- **主备切换**：支持 fallback chain，provider A → provider B → provider C

#### 需求 2: 企业级特性

- **多租户/会话隔离**：每个会话一个 Agent 实例，互不干扰，用户数据隔离
- **并发会话**：支持同一租户下多个用户同时使用
- **RBAC 权限**：基于角色的访问控制，权限具有可观测性
- **审计日志**：完整的操作审计记录，不可篡改
- **监控面板**：实时指标、历史趋势、异常告警
- **对话分析**：自动评估响应质量，支持人工标注
- **回归评估**：标注数据集驱动的模型切换回归测试
- **协作能力**：支持多用户协作场景
- **私有化分布式部署**：使用 Docker 部署到自有服务器

#### 需求 3: 快速业务接入

- **知识库**：RAG 检索增强生成，支持多种文档格式
- **智能助手**：开箱即用的企业助手模板
- **客服场景**：预配置 FAQ + 意图识别 + 人机协作
- **AI 电话**：TTS/STT + 电话网关集成

#### 需求 4: 精确清理

- 删除所有与企业级使用无关的功能
- 避免过度删除导致核心功能异常
- 先分析依赖关系，再逐模块删除

#### 需求 5: 开发环境

- 本地开发测试：macOS (Apple Silicon M5)
- 生产部署：Linux 服务器
- 部署方式：Docker 容器化
- **删除所有与 Docker 部署无关的系统兼容配置**（Windows、Nix、Homebrew 等）

#### 需求 6: 协议约束

- **仅支持两种标准协议**：
  - OpenAI 兼容协议（Chat Completions API + Responses API）
  - Anthropic Messages API
- **删除所有非标准协议**：Codex CLI 二进制协议、AWS Bedrock、GitHub Copilot 特定协议等

### 0.3 设计原则

| 原则 | 说明 |
|------|------|
| **KISS** | 追求代码和设计的极致简洁，拒绝不必要的复杂性 |
| **YAGNI** | 仅实现当前明确所需的功能，抵制过度设计 |
| **DRY** | 消除重复代码，统一相似功能的实现方式 |
| **SOLID** | 单一职责、开闭原则、里氏替换、接口隔离、依赖反转 |

---

## 目录

1. [代码级深度分析](#1-代码级深度分析)
2. [协议层分析：删除/保留决策](#2-协议层分析删除保留决策)
3. [传输层 & 适配器分析](#3-传输层--适配器分析)
4. [工具系统逐文件分析](#4-工具系统逐文件分析)
5. [Gateway 消息平台分析](#5-gateway-消息平台分析)
6. [Agent 核心模块分析](#6-agent-核心模块分析)
7. [hermes_cli 模块分析](#7-hermes_cli-模块分析)
8. [Skills 系统拆除方案](#8-skills-系统拆除方案)
9. [完整删除/保留/改造清单](#9-完整删除保留改造清单)
10. [改造阶段计划](#10-改造阶段计划)
11. [目标企业架构](#11-目标企业架构)

---

## 1. 代码级深度分析

### 1.1 项目规模（实际统计）

| 指标 | 数值 |
|------|------|
| Python 核心文件 | ~200+ 个 (agent/ + tools/ + gateway/ + hermes_cli/ + cron/ + acp_adapter/ + 根目录) |
| 核心代码量 | ~180,000+ 行 |
| 最大单文件 | tui_gateway/server.py (313KB), run_agent.py (232KB), hermes_state.py (184KB), gateway/run.py (19,875行), cli.py (16,057行) |
| Agent 模块 | agent/ 79 个文件 (含 lsp/ 10个, transports/ 10个, secret_sources/ 2个) |
| 工具模块 | tools/ 72 个文件 (含 computer_use/ 6个, environments/ 11个) |
| CLI 模块 | hermes_cli/ 117 个文件 (含 dashboard_auth/ 11个, proxy/ 6个) |
| 前端文件 | apps/desktop 280 文件, web/ 72 文件 (React/TypeScript), ui-tui/ 13 文件 |
| Gateway | gateway/ 30 个文件, tui_gateway/ 7 个文件 |
| 其他模块 | cron/ 2个, acp_adapter/ 10个, providers/ 3个, scripts/ 25+个 |
| 测试 | **无** (tests/ 目录不存在，已被删除) |

### 1.2 已确认的现有架构流程（代码验证）

```
用户输入
  → gateway/run.py (消息平台适配) 或 cli.py (CLI交互)
  → run_agent.py → AIAgent.run_conversation()
    → agent/conversation_loop.py:run_conversation() [第364行, 4904行文件]
      → 步骤1: _install_safe_stdio() — 防broken pipe
      → 步骤2: _ensure_db_session() — SQLite会话初始化
      → 步骤3: set_runtime_main() — 通知auxiliary_client当前主模型
      → 步骤4: set_current_write_origin() — 技能写入来源标记
      → 步骤5: _restore_primary_runtime() — 恢复主模型(从上一轮fallback)
      → 步骤6: 预处理(surrogate清理, task_id生成, 重置计数器)
      → 步骤7: pre_llm_call 插件钩子
      → 步骤8: 主循环{模型调用 → 工具执行 → 结果反馈}
        → agent/chat_completion_helpers.py (LLM API调用)
        → agent/tool_executor.py:execute_tool_calls_concurrent() [第180行]
          → interrupt检查 → 参数解析 → Tool Search解包 → guardrail检查
          → pre_tool_call钩子 → ThreadPoolExecutor并发(最多8 worker)
        → agent/error_classifier.py:classify_api_error() [第441行]
          → FailoverReason枚举(24种失败原因) → ClassifiedError(含恢复策略)
      → 步骤9: 持久化(_persist_session, _save_session_log)
      → 步骤10: 背景review线程(技能/记忆改进建议)
```

### 1.3 数据层现状（代码验证）

`hermes_state.py` 的实际实现：
- SQLite + WAL模式 (含NFS/SMB降级到DELETE模式的兼容逻辑)
- FTS5全文搜索 (messages_fts + messages_fts_trigram 虚拟表)
- Schema Version 14 (迭代了14个版本)
- 表结构: sessions, messages, 多个FTS触发器
- 单文件数据库: `~/.hermes/state.db`

---

## 2. 协议层分析：删除/保留决策

### 2.1 当前支持的协议（代码验证）

| 协议 | 传输层文件 | api_mode值 | 使用场景 |
|------|----------|------------|----------|
| **OpenAI Chat Completions** | `agent/transports/chat_completions.py` (31,431B) | `chat_completions` | 16+提供商: OpenRouter, Nous, NVIDIA, Qwen, Ollama, DeepSeek, xAI, Kimi等 |
| **OpenAI Responses API** | `agent/transports/codex.py` (16,981B) | `codex_responses` | GPT-5.x 系列模型的官方API路径 |
| **Anthropic Messages** | `agent/transports/anthropic.py` (7,399B) | `anthropic_messages` | Anthropic官方API |
| **Codex App-Server** | `agent/transports/codex_app_server.py` (14,808B) | `codex_app_server` | Codex CLI二进制(JSON-RPC over stdio) |
| **Codex App-Server Session** | `agent/transports/codex_app_server_session.py` (37,141B) | - | App-server会话管理 |
| **Codex Event Projector** | `agent/transports/codex_event_projector.py` (12,736B) | - | 事件投影到Hermes展示层 |
| **Bedrock** | 引用在`__init__.py`第66行 | `bedrock` | AWS Bedrock |
| **Hermes Tools MCP** | `agent/transports/hermes_tools_mcp_server.py` (9,140B) | - | MCP Server封装Hermes工具 |

### 2.2 协议决策

```
✅ KEEP (符合目标):
  chat_completions.py    → OpenAI Chat Completions API (核心，标准协议)
  codex.py               → OpenAI Responses API (GPT-5.x官方路径，标准协议)
  anthropic.py           → Anthropic Messages API (核心，标准协议)

❌ DELETE (不符合目标):
  codex_app_server.py           → Codex CLI二进制协议，非标准API
  codex_app_server_session.py   → 同上，会话管理
  codex_event_projector.py      → 同上，事件投影
  hermes_tools_mcp_server.py    → MCP封装，非协议层
  bedrock引用                   → AWS特定协议
```

---

## 3. 传输层 & 适配器分析

### 3.1 传输层基础架构

`agent/transports/__init__.py` 实现了注册/发现机制:
- `register_transport(api_mode, transport_cls)` — 注册传输类
- `get_transport(api_mode)` — 获取传输实例
- `_discover_transports()` — 自动发现 (第49-68行)
  - 当前导入: anthropic, codex, chat_completions, bedrock
  - 改造: 移除bedrock导入

### 3.2 适配器文件

| 文件 | 大小 | 作用 | 决策 |
|------|------|------|------|
| `agent/anthropic_adapter.py` | 96,763B | Anthropic消息格式转换、工具转换、流处理、thinking签名 | ✅ KEEP |
| `agent/codex_responses_adapter.py` | 57,886B | OpenAI Responses API格式转换、reasoning处理 | ✅ KEEP (需清理Codex特定路径) |
| `agent/codex_runtime.py` | 22,615B | Codex运行时管理、Codex CLI子进程调用 | ❌ DELETE (100% Codex CLI特定代码) |
| `agent/copilot_acp_client.py` | 24,424B | GitHub Copilot ACP客户端 | ❌ DELETE |

### 3.3 模型提供商插件

`plugins/model-providers/` 目录 (4个):
- `anthropic/` — Anthropic native API → ✅ KEEP
- `custom/` — 自定义OpenAI兼容端点 → ✅ KEEP
- `openai-codex/` — OpenAI Responses API → ✅ KEEP (需清理Codex CLI特定路径)
- `openrouter/` — OpenRouter聚合器 → ✅ KEEP

`providers/__init__.py` 实现了双层发现:
1. 插件目录 `plugins/model-providers/<name>/` 
2. 用户插件 `$HERMES_HOME/plugins/model-providers/<name>/`
3. 遗留单文件 `providers/<name>.py`

### 3.4 凭证池和fallback机制

`agent/credential_pool.py` (99,638B) 核心类:
- `PooledCredential` — 单个凭证条目(含优先级、过期时间)
- `CredentialPool` — 凭证池(多来源: env, config, OAuth)
- `load_pool(provider)` — 加载指定provider的凭证池
- 支持: 手动优先级、自动轮换、OAuth刷新、速率限制退避

`hermes_cli/fallback_config.py` (72行) 现有fallback链:
- 读取 `fallback_providers` (新格式) 和 `fallback_model` (旧格式)
- 去重逻辑(按provider+model+base_url)
- 简单链式fallback: provider A → provider B → provider C

`agent/error_classifier.py` FailoverReason 枚举 (24种):
- auth, auth_permanent, billing, rate_limit, overloaded, server_error
- timeout, context_overflow, payload_too_large, image_too_large
- model_not_found, provider_policy_blocked, content_policy_blocked
- format_error, invalid_encrypted_content, multimodal_tool_content_unsupported
- thinking_signature, long_context_tier, oauth_long_context_beta_forbidden
- llama_cpp_grammar_pattern, unknown

ClassifiedError 含恢复策略: retryable, should_compress, should_rotate_credential, should_fallback

---

## 4. 工具系统逐文件分析

### 4.1 ✅ 保留 (核心Agent功能)

| 文件 | 行数 | 作用 | 原因 |
|------|------|------|------|
| `tools/registry.py` | ~200 | 工具注册中心 | 核心基础设施，所有工具依赖 |
| `tools/web_tools.py` | ~500 | Web搜索和内容提取 | 企业核心功能 |
| `tools/file_tools.py` | ~ | 文件操作 | 企业核心功能 |
| `tools/file_operations.py` | ~ | 文件操作底层 | 安全检查 |
| `tools/file_state.py` | ~ | 跨Agent文件状态协调 | 并发Agent需要 |
| `tools/terminal_tool.py` | ~ | 终端/Shell执行 | 核心工具 |
| `tools/code_execution_tool.py` | ~ | 代码沙箱执行 | 核心工具 |
| `tools/mcp_tool.py` | ~ | MCP协议工具集成 | 扩展能力 |
| `tools/memory_tool.py` | ~ | 记忆存储/检索 | 知识库基础 |
| `tools/approval.py` | ~ | 危险命令审批 | 安全必需 |
| `tools/path_security.py` | ~ | 路径安全验证 | 安全必需 |
| `tools/tirith_security.py` | ~ | 预执行安全扫描 | 安全必需 |
| `tools/threat_patterns.py` | ~ | 威胁模式检测 | 安全必需 |
| `tools/checkpoint_manager.py` | ~ | 文件系统检查点 | 可靠性 |
| `tools/todo_tool.py` | ~ | 任务管理 | 核心工具 |
| `tools/session_search_tool.py` | ~ | 会话搜索 | 对话检索 |
| `tools/tool_search.py` | ~ | 渐进式工具披露 | 大规模工具集 |
| `tools/delegate_tool.py` | ~ | 子Agent委托 | 复杂任务分解 |
| `tools/clarify_tool.py` + `clarify_gateway.py` | ~ | 交互式澄清问题 | 人机协作 |
| `tools/vision_tools.py` | ~ | 视觉分析 | 多模态能力 |
| `tools/interrupt.py` | ~ | 中断信号 | Agent控制 |
| `tools/lazy_deps.py` | ~ | 懒加载依赖 | 启动优化 |
| `tools/process_registry.py` | ~ | 后台进程管理 | 基础设施 |
| `tools/schema_sanitizer.py` | ~ | Schema兼容性 | 跨提供商兼容 |
| `tools/tool_output_limits.py` | ~ | 工具输出截断 | 上下文管理 |
| `tools/tool_result_storage.py` | ~ | 大结果持久化 | 上下文管理 |
| `tools/budget_config.py` | ~ | 预算配置 | 成本控制 |
| `tools/url_safety.py` | ~ | URL安全检查 | SSRF防护 |
| `tools/website_policy.py` | ~ | 网站访问策略 | 安全策略 |
| `tools/openrouter_client.py` | ~ | OpenRouter共享客户端 | 辅助LLM调用 |
| `tools/mcp_oauth.py` + `mcp_oauth_manager.py` | ~ | MCP OAuth认证 | MCP工具集成 |
| `tools/cronjob_tools.py` | ~ | 定时任务管理 | 自动化 |
| `tools/computer_use_tool.py` + `tools/computer_use/` | ~ | 计算机操作 | 自动化能力 |
| 其他基础设施: `ansi_strip.py`, `binary_extensions.py`, `fuzzy_match.py`, `patch_parser.py`, `env_passthrough.py`, `env_probe.py`, `thread_context.py`, `slash_confirm.py`, `debug_helpers.py`, `osv_check.py`, `managed_tool_gateway.py`, `credential_files.py`, `tool_backend_helpers.py` | - | 基础设施 | 被其他核心工具依赖 |

### 4.2 ❌ 删除 (非企业场景)

| 文件 | 原因 |
|------|------|
| `tools/discord_tool.py` | Discord集成，非企业场景 |
| `tools/homeassistant_tool.py` | 智能家居，非企业场景 |
| `tools/kanban_tools.py` | Kanban看板，个人工具 |
| `tools/image_generation_tool.py` | AI图片生成，非企业核心 |
| `tools/transcription_tools.py` | 语音转录，非企业核心 |
| `tools/tts_tool.py` | TTS语音合成，非企业核心 |
| `tools/voice_mode.py` | CLI语音模式，非企业场景 |
| `tools/feishu_doc_tool.py` | 飞书文档读取，非通用 |
| `tools/feishu_drive_tool.py` | 飞书云盘操作，非通用 |
| `tools/send_message_tool.py` | 跨平台消息发送，非企业场景 |
| `tools/neutts_synth.py` | 语音合成，非企业核心 |
| `tools/fal_common.py` | FAL.ai图像生成SDK |
| `tools/xai_http.py` | xAI HTTP专用，已有标准协议 |
| `tools/yuanbao_tools.py` | 元宝平台专用 |
| `tools/mixture_of_agents_tool.py` | MoA工具(与多模型路由冲突) |

### 4.3 ❌ 删除 (Skills系统，36个文件耦合)

| 文件 | 原因 |
|------|------|
| `tools/skill_manager_tool.py` | LLM调用的技能管理工具 |
| `tools/skills_tool.py` | 技能视图/加载工具 |
| `tools/skill_provenance.py` | 技能写入来源追踪 |
| `tools/skill_usage.py` | 技能使用统计 |
| `tools/skills_ast_audit.py` | 技能Python文件审计 |
| `tools/skills_guard.py` | 外部技能安全扫描 |
| `tools/skills_hub.py` | 技能市场管理 |
| `tools/skills_sync.py` | 技能同步 |

---

## 5. Gateway 消息平台分析

### 5.1 Platform枚举 (gateway/config.py 第100-171行)

当前定义的平台枚举值 (**20个**，但仅 5 个有实际适配器实现):
```python
LOCAL, TELEGRAM, DISCORD, SLACK, SIGNAL, MATTERMOST, MATRIX,
HOMEASSISTANT, EMAIL, SMS, DINGTALK, API_SERVER, WEBHOOK,
FEISHU, WECOM, WECOM_CALLBACK, WEIXIN, BLUEBUBBLES, QQBOT, YUANBAO
```

**僵尸导入警告**: `gateway/run.py:_create_adapter()` 中存在 12 个指向不存在文件的 `from gateway.platforms.xxx import` 语句(TELEGRAM, SLACK, SIGNAL, HOMEASSISTANT, EMAIL, SMS, DINGTALK, WEIXIN, MATRIX, BLUEBUBBLES, QQBOT, YUANBAO)，会在运行时抛出 `ImportError`。

### 5.2 实际实现的适配器 (gateway/platforms/)

| 文件 | 类 | 决策 |
|------|-----|------|
| `api_server.py` | `APIServerAdapter` (第692行) | ✅ KEEP — REST API基础 |
| `webhook.py` | `WebhookAdapter` (第100行) | ✅ KEEP — 通用Webhook |
| `feishu.py` | `FeishuAdapter` (第1409行) | ✅ KEEP — 飞书(中国企业) |
| `wecom.py` | `WeComAdapter` (第142行) | ✅ KEEP — 企业微信 |
| `wecom_callback.py` | `WecomCallbackAdapter` (第65行) | ✅ KEEP — 企业微信回调 |

**注意**: 其他平台枚举值(TELEGRAM, DISCORD, SLACK等)只有枚举定义，**实际的适配器代码已被删除**。需要清理枚举值和相关配置引用。

### 5.3 Gateway核心 (gateway/run.py, 19,875行)

当前gateway/run.py包含:
- Agent缓存管理(LRU, 128个上限, 1小时空闲TTL)
- 平台适配器生命周期管理
- 消息路由和分发
- 会话管理
- 需要大幅简化: 移除个人用户功能、移除已删除平台的引用

---

## 6. Agent 核心模块分析

### 6.1 ✅ 保留并增强

| 文件 | 大小 | 作用 | 改造方向 |
|------|------|------|----------|
| `agent/conversation_loop.py` | 4,904行 | 核心对话循环 | 添加Planner阶段 |
| `agent/agent_init.py` | 1,668行 | Agent初始化 | 添加tenant_id等参数 |
| `agent/agent_runtime_helpers.py` | 2,411行 | 运行时辅助 | 扩展模型切换 |
| `agent/chat_completion_helpers.py` | 2,367行 | LLM API调用 | 多模型路由 |
| `agent/tool_executor.py` | ~1,500行 | 工具执行器 | 添加权限检查钩子 |
| `agent/context_compressor.py` | 2,078行 | 上下文压缩 | 保留 |
| `agent/credential_pool.py` | 99,638B | 凭证池 | 扩展多模型凭证 |
| `agent/error_classifier.py` | ~1,200行 | 错误分类 | 保留并增强 |
| `agent/usage_pricing.py` | ~900行 | Token成本计算 | 扩展为企业成本追踪 |
| `agent/credits_tracker.py` | ~700行 | 使用量追踪 | 扩展 |
| `agent/memory_manager.py` | ~600行 | 记忆管理 | 扩展为RAG知识库 |
| `agent/prompt_builder.py` | ~1,200行 | 系统提示词构建 | **重大改造**: 去除Skills依赖 |
| `agent/model_metadata.py` | 80,769B | 模型能力和上下文 | 扩展为模型注册中心 |
| `agent/auxiliary_client.py` | 5,792行 | 辅助LLM客户端 | 保留并增强 |
| `agent/anthropic_adapter.py` | 96,763B | Anthropic适配 | 保留 |
| `agent/codex_responses_adapter.py` | 57,886B | Responses API适配 | 清理Codex特定路径 |
| `agent/file_safety.py` | 26,122B | 文件安全 | 保留 |
| `agent/prompt_caching.py` | ~2,400B | 提示缓存 | 保留 |
| `agent/redact.py` | 19,538B | 敏感信息脱敏 | 保留 |
| `agent/i18n.py` | 9,826B | 国际化 | 简化(统一英文) |
| `agent/account_usage.py` | 21,313B | 账户用量 | 保留 |
| `agent/message_sanitization.py` | 17,594B | 消息清理 | 保留 |
| `agent/tool_guardrails.py` | 17,934B | 工具护栏 | 保留并添加RBAC |
| `agent/tool_dispatch_helpers.py` | 14,802B | 工具分发辅助 | 保留 |
| `agent/display.py` | 39,503B | 展示层 | 保留(简化) |
| `agent/insights.py` | 39,007B | 洞察分析 | 保留 |
| `agent/background_review.py` | 30,115B | 背景review | **重大简化**: 删除SKILL_REVIEW_PROMPT(104行), COMBINED_REVIEW_PROMPT(83行), 技能工具白名单, review_skills参数 (~50%+代码删除) |
| `agent/curator.py` + `curator_backup.py` | 78,324B+26,741B | 策展系统 | 评估是否保留 |
| `agent/shell_hooks.py` | 30,018B | Shell钩子 | 保留(安全相关) |
| `agent/trajectory.py` | 2,028B | 轨迹保存 | 保留 |
| `agent/title_generator.py` | 6,128B | 标题生成 | 保留 |
| `agent/context_references.py` | 16,914B | 上下文引用 | 保留 |
| `agent/retry_utils.py` | 1,812B | 重试工具 | 保留 |

### 6.2 ❌ 删除

| 文件 | 大小 | 原因 |
|------|------|------|
| `agent/skill_utils.py` | ~ | Skills元数据工具 |
| `agent/skill_bundles.py` | ~ | Skills打包 |
| `agent/skill_commands.py` | ~ | Skills命令 |
| `agent/skill_preprocessing.py` | ~ | Skills预处理 |
| `agent/image_gen_provider.py` | 10,632B | 图片生成提供者 |
| `agent/image_gen_registry.py` | 5,158B | 图片生成注册表 |
| `agent/image_routing.py` | 19,696B | 图片路由 |
| `agent/transcription_provider.py` | 6,894B | 转录提供者 |
| `agent/transcription_registry.py` | 4,124B | 转录注册表 |
| `agent/tts_provider.py` | 10,331B | TTS提供者 |
| `agent/tts_registry.py` | 4,411B | TTS注册表 |
| `agent/lmstudio_reasoning.py` | 2,026B | LM Studio推理 |
| `agent/codex_runtime.py` | 22,615B | Codex CLI运行时 (100% Codex特定) |
| `agent/copilot_acp_client.py` | 24,424B | Copilot ACP |
| `agent/lsp/` | 目录 | LSP语言服务器 |
| `agent/manual_compression_feedback.py` | 1,565B | 手动压缩反馈 |
| `agent/markdown_tables.py` | 10,258B | Markdown表格 |
| `agent/subdirectory_hints.py` | 10,028B | 子目录提示 |
| `agent/portal_tags.py` | 2,367B | Portal标签 |
| `agent/nous_rate_guard.py` | 11,090B | Nous速率限制 |
| `agent/secret_sources/` | 2文件 | Bitwarden集成, 非企业场景 |
| `agent/stream_diag.py` | - | 流诊断调试工具 |

---

## 7. hermes_cli 模块分析

### 7.1 ✅ 保留

| 文件 | 原因 |
|------|------|
| `hermes_cli/main.py` (15,679行) | CLI入口，需大幅简化 |
| `hermes_cli/config.py` | 配置管理核心 |
| `hermes_cli/env_loader.py` | 环境变量加载 |
| `hermes_cli/fallback_config.py` (72行) | Fallback链配置 |
| `hermes_cli/providers.py` (721行) | 提供商身份管理 |
| `hermes_cli/models.py` (3,880行) | 模型目录 |
| `hermes_cli/model_catalog.py` | 模型编目 |
| `hermes_cli/model_normalize.py` | 模型名标准化 |
| `hermes_cli/model_switch.py` | 模型切换 |
| `hermes_cli/plugins.py` | 插件系统(需清理已删除插件引用) |
| `hermes_cli/plugins_cmd.py` | 插件CLI命令 |
| `hermes_cli/doctor.py` | 配置检查诊断 |
| `hermes_cli/setup.py` | 安装设置 |
| `hermes_cli/tools_config.py` | 工具配置 |
| `hermes_cli/auth.py` + `auth_commands.py` | 认证管理 |
| `hermes_cli/web_server.py` | Web Dashboard后端(需改造) |
| `hermes_cli/service_manager.py` | 服务管理 |

### 7.2 ❌ 删除

| 文件 | 原因 |
|------|------|
| `cli.py` (16,057行) | 大型交互式CLI，企业使用API |
| `hermes_cli/curses_ui.py` | Curses UI |
| `hermes_cli/banner.py` | ASCII Art Banner |
| `hermes_cli/clipboard.py` | 剪贴板 |
| `hermes_cli/claw.py` | Claw集成 |
| `hermes_cli/goals.py` | 目标追踪 |
| `hermes_cli/portal_cli.py` | Portal CLI |
| `hermes_cli/oneshot.py` | Oneshot模式 |
| `hermes_cli/skin_engine.py` | 皮肤引擎 |
| `hermes_cli/tips.py` | 提示功能 |
| `hermes_cli/xai_retirement.py` | xAI退役通知 |
| `hermes_cli/gateway_windows.py` | Windows网关 |
| `hermes_cli/psutil_android.py` | Android psutil |
| `hermes_cli/nous_account.py` | Nous账户 |
| `hermes_cli/nous_subscription.py` | Nous订阅 |
| `hermes_cli/skills_config.py` | Skills配置 |
| `hermes_cli/skills_hub.py` | Skills市场 |
| `hermes_cli/bundles.py` | Skills打包 |
| `hermes_cli/profiles.py` | ✅ KEEP — 多实例隔离系统，企业多租户部署需要 |
| `hermes_cli/profile_describer.py` | Skills配置描述 |
| `hermes_cli/profile_distribution.py` | Skills配置分发 |
| `hermes_cli/curator.py` | 策展CLI |
| `hermes_cli/backup.py` | 备份(个人功能) |
| `hermes_cli/relaunch.py` | 重启动 |
| `hermes_cli/completion.py` | Shell补全 |
| `hermes_cli/colors.py` | 颜色主题 |
| `hermes_cli/dump.py` | 调试dump |
| `hermes_cli/voice.py` | 语音CLI |
| `hermes_cli/telegram_managed_bot.py` | Telegram托管Bot |
| `hermes_cli/slack_cli.py` | Slack CLI |
| `hermes_cli/dingtalk_auth.py` | 钉钉认证 |
| `hermes_cli/copilot_auth.py` | Copilot认证 |
| `hermes_cli/codex_models.py` | Codex模型 |
| `hermes_cli/codex_runtime_plugin_migration.py` | Codex插件迁移 |
| `hermes_cli/codex_runtime_switch.py` | Codex运行时切换 |
| `hermes_cli/container_boot.py` | 容器引导 |
| `hermes_cli/kanban*.py` | Kanban CLI |
| `hermes_cli/partial_compress.py` | 部分压缩 |
| `hermes_cli/migrate.py` | 迁移工具 |
| `hermes_cli/inventory.py` | 清单 |
| `hermes_cli/uninstall.py` | 卸载 |
| `hermes_cli/browser_connect.py` | 浏览器连接 |

---

## 8. Skills 系统拆除方案

### 8.1 耦合范围（代码验证，实际 > 50个文件）

Skills系统涉及 **50+ 个文件** 直接引用 (计划原始估计 36 个，代码深度验证后发现实际范围更大):

**agent/ 核心模块 (8个):**
```
agent/prompt_builder.py       — 151处skill引用(核心耦合)
agent/skill_utils.py          — SKILL.md解析引擎
agent/skill_bundles.py         — 技能打包
agent/skill_commands.py        — 斜杠命令
agent/skill_preprocessing.py   — 预处理
agent/system_prompt.py         — 系统提示组装
agent/curator_backup.py        — 策展备份
agent/display.py               — 展示层(技能发现)
```

**tools/ 工具模块 (31个文件含skill引用):**
```
专用skill文件 (8个):
tools/skill_manager_tool.py    — 技能管理工具(LLM调用)
tools/skills_tool.py           — 技能视图/加载工具
tools/skill_provenance.py      — 技能写入来源追踪
tools/skill_usage.py           — 技能使用统计
tools/skills_ast_audit.py      — 技能Python文件审计
tools/skills_guard.py          — 外部技能安全扫描
tools/skills_hub.py            — 技能市场管理
tools/skills_sync.py           — 技能同步

附带skill引用 (23个):
approval.py, clarify_tool.py, code_execution_tool.py, computer_use/__init__.py,
credential_files.py, cronjob_tools.py, env_passthrough.py,
environments/{docker,file_sync,managed_modal,modal,singularity,ssh}.py,
file_tools.py, kanban_tools.py, lazy_deps.py, mcp_oauth.py,
memory_tool.py, path_security.py, terminal_tool.py, threat_patterns.py, url_safety.py
```

**gateway/ 网关模块 (100+ 处引用):**
```
gateway/run.py                 — 8个skill模块import, 100+处引用(技能加载/斜杠命令/自动绑定)
gateway/config.py              — channel_skill_bindings YAML配置
gateway/platforms/base.py      — auto_skill字段, resolve_channel_skills()
gateway/platforms/webhook.py   — 15+处引用(路由级skill加载)
gateway/platforms/api_server.py — GET /v1/skills 端点, cron job skill字段
gateway/session.py             — skill重新注入注释
gateway/stream_events.py       — skill引用
```

**hermes_cli/ CLI模块 (10+个文件):**
```
hermes_cli/skills_config.py    — 技能配置
hermes_cli/skills_hub.py       — 技能市场
hermes_cli/bundles.py          — 技能打包
hermes_cli/profiles.py         — 技能配置文件
hermes_cli/profile_describer.py — 技能配置描述
hermes_cli/profile_distribution.py — 技能配置分发
hermes_cli/plugins.py          — register_skill() 插件API
hermes_cli/commands.py         — 技能命令自动补全
hermes_cli/main.py             — 打包技能同步
hermes_cli/prompt_size.py      — _SKILLS_BLOCK_RE 测量
hermes_cli/session_recap.py    — skill_manage/skill_view 路径
```

**其他模块:**
```
cli.py                         — CLI引用
cron/jobs.py                   — rewrite_skill_refs
cron/scheduler.py              — 定时任务
gateway/run.py                 — 网关
gateway/platforms/api_server.py — API服务器
gateway/platforms/webhook.py   — Webhook
hermes_cli/config.py           — 配置
hermes_cli/commands.py         — 命令
hermes_constants.py            — get_skills_dir(), get_bundled_skills_dir()
model_tools.py                 — 工具分发
tui_gateway/server.py          — TUI网关
```

### 8.2 关键耦合点深度分析

**agent/background_review.py (30,115B) — Skills 深度耦合:**
- `_SKILL_REVIEW_PROMPT` (104行): 专门用于审查技能更新的提示词
- `_COMBINED_REVIEW_PROMPT` (83行): 记忆+技能合并审查提示词
- `_MEMORY_REVIEW_PROMPT` (34行): 包含技能相关内容
- 技能工具白名单: `enabled_toolsets=["memory", "skills"]`
- `review_skills` 参数控制审查行为
- **约 50%+ 代码与 Skills 相关，简化工作量被严重低估**

**hermes_cli/plugins.py — PluginContext.register_skill() (第925-967行):**
- 插件系统的公开 API 方法，允许插件注册只读技能
- `PluginManager._plugin_skills` 字典存储已注册的插件技能
- `find_plugin_skill()`, `list_plugin_skills()`, `remove_plugin_skill()` 三个管理方法
- 导入 `agent.skill_utils._NAMESPACE_RE` 进行名称校验
- **删除 Skills 系统需要废弃此 API 并更新插件 SDK 文档**

### 8.3 拆除策略

**核心函数 `build_skills_system_prompt()` (prompt_builder.py 第1075行)**:
- 扫描`skills/`目录下所有SKILL.md
- 两层缓存: 内存LRU(8条目) + 磁盘快照(mtime/size manifest)
- 解析YAML frontmatter(platforms, conditions)
- 按平台/工具可用性过滤
- 按分类组织输出

**拆除步骤 (更新: 实际范围 50+ 文件)**:
1. 替换`build_skills_system_prompt()`为空实现(返回"")
2. 替换`SKILLS_GUIDANCE`常量为企业定制指导文本
3. 删除所有`agent/skill_*.py`模块 (4个)
4. 删除所有`tools/skill*.py`模块 (8个)
5. 删除`hermes_cli/skills_*.py`等CLI模块 (6个)
6. 清理 agent/ 中 8 个文件的import引用
7. 清理 tools/ 中 23 个文件的skill引用
8. 清理 gateway/ 中 5 个文件的skill引用 (含 100+ 处 gateway/run.py 引用)
9. 清理 hermes_cli/ 中 10+ 个文件的skill引用
10. 废弃 `hermes_cli/plugins.py:PluginContext.register_skill()` 公开 API
11. 重写 `agent/background_review.py` (删除 ~50%+ skill 相关代码)
12. 删除 gateway/platforms/api_server.py 的 `GET /v1/skills` 端点
13. 删除 gateway/platforms/base.py 的 `auto_skill` 和 `resolve_channel_skills()`
14. 删除`skills/`和`optional-skills/`目录
15. 从`hermes_constants.py`移除 `get_skills_dir()`, `get_bundled_skills_dir()` 等
16. 更新`model_tools.py`和`toolsets.py`中的工具注册
17. 更新`cron/jobs.py`中的 `rewrite_skill_refs`
18. 删除或更新 `hermes_cli/prompt_size.py` 中的 `_SKILLS_BLOCK_RE`

---

## 9. 完整删除/保留/改造清单

### 9.1 目录级删除

```
apps/                       # 桌面应用(280文件)
website/                    # 文档网站(338文档)
ui-tui/                     # 终端UI
tui_gateway/                # TUI网关
acp_adapter/                # ACP协议适配器(非标准协议)
acp_registry/               # ACP注册表
skills/                     # 内置技能(19类)
optional-skills/            # 可选技能(19类)
optional-mcps/              # 可选MCP
nix/                        # Nix配置
packaging/                  # 打包
datagen-config-examples/    # 数据示例
infographic/                # 信息图
assets/                     # 静态资源
locales/                    # i18n
.idea/                      # IDE配置
.opencode/                  # OpenCode
.plans/ (旧计划文件)         # 仅保留当前计划
```

### 9.2 协议/传输层删除

```
agent/transports/codex_app_server.py          # 删除
agent/transports/codex_app_server_session.py  # 删除
agent/transports/codex_event_projector.py     # 删除
agent/transports/hermes_tools_mcp_server.py   # 删除
agent/copilot_acp_client.py                   # 删除
agent/codex_runtime.py                        # 删除 (100% Codex CLI代码)
agent/codex_responses_adapter.py              # 保留+重命名 (通用Responses API适配器,"Codex"仅历史命名)
                                              #   建议: 重命名为 agent/responses_adapter.py
                                              #   函数重命名: _preflight_codex_input_items → _preflight_responses_input_items 等
```

### 9.3 Skills系统删除 (36个文件引用需清理)

```
agent/skill_utils.py           # 删除
agent/skill_bundles.py         # 删除
agent/skill_commands.py        # 删除
agent/skill_preprocessing.py   # 删除
tools/skill_manager_tool.py    # 删除
tools/skills_tool.py           # 删除
tools/skill_provenance.py      # 删除
tools/skill_usage.py           # 删除
tools/skills_ast_audit.py      # 删除
tools/skills_guard.py          # 删除
tools/skills_hub.py            # 删除
tools/skills_sync.py           # 删除
hermes_cli/skills_config.py    # 删除
hermes_cli/skills_hub.py       # 删除
hermes_cli/bundles.py          # 删除
hermes_cli/profiles.py         # 删除
hermes_cli/profile_describer.py # 删除
hermes_cli/profile_distribution.py # 删除
```

### 9.4 Agent子模块删除

```
agent/image_gen_provider.py    # 删除
agent/image_gen_registry.py    # 删除
agent/image_routing.py         # 删除
agent/transcription_provider.py # 删除
agent/transcription_registry.py # 删除
agent/tts_provider.py          # 删除
agent/tts_registry.py          # 删除
agent/lmstudio_reasoning.py    # 删除
agent/lsp/                     # 删除
agent/manual_compression_feedback.py # 删除
agent/markdown_tables.py       # 删除
agent/subdirectory_hints.py    # 删除
agent/portal_tags.py           # 删除
agent/nous_rate_guard.py       # 删除
```

### 9.5 工具删除

```
tools/discord_tool.py, homeassistant_tool.py, kanban_tools.py
tools/image_generation_tool.py, transcription_tools.py, tts_tool.py
tools/voice_mode.py, feishu_doc_tool.py, feishu_drive_tool.py
tools/send_message_tool.py, neutts_synth.py, fal_common.py
tools/xai_http.py, yuanbao_tools.py, mixture_of_agents_tool.py
```

**toolsets.py 僵尸引用清理**:
- `_HERMES_CORE_TOOLS` 中的 browser_* 工具(browser_navigate, browser_snapshot 等)无对应 .py 实现文件
- 移除 browser, skill, image_gen, tts, discord, homeassistant, kanban, spotify 等工具集定义
- 移除对应的 hermes-* 平台工具集中的引用
- 清理 `TOOLSETS` dict 中约 40 个条目

### 9.6 CLI模块删除

```
cli.py (16,057行)
hermes_cli/curses_ui.py, banner.py, clipboard.py, claw.py, goals.py
hermes_cli/portal_cli.py, oneshot.py, skin_engine.py, tips.py
hermes_cli/xai_retirement.py, gateway_windows.py, psutil_android.py
hermes_cli/nous_account.py, nous_subscription.py
hermes_cli/curator.py, backup.py, relaunch.py, completion.py, colors.py
hermes_cli/dump.py, voice.py, telegram_managed_bot.py, slack_cli.py
hermes_cli/dingtalk_auth.py, copilot_auth.py
hermes_cli/codex_models.py, codex_runtime_plugin_migration.py, codex_runtime_switch.py
hermes_cli/container_boot.py, kanban*.py, partial_compress.py
hermes_cli/migrate.py, inventory.py, uninstall.py, browser_connect.py
```

### 9.7 插件删除

```
plugins/spotify/, plugins/kanban/, plugins/hermes-achievements/
plugins/disk-cleanup/, plugins/security-guidance/, plugins/image_gen/
```

### 9.8 Gateway清理 (详细子步骤)

```
9.8.1 清理 Platform 枚举 (gateway/config.py)
      - 保留: API_SERVER, WEBHOOK, FEISHU, WECOM, WECOM_CALLBACK
      - 删除其余 15 个枚举值
      - 更新 155 处 Platform 引用

9.8.2 删除 gateway/run.py 中的僵尸导入 (12处, 均指向不存在的文件)
      - TELEGRAM, SLACK, SIGNAL, HOMEASSISTANT, EMAIL, SMS, DINGTALK
      - WEIXIN, MATRIX, BLUEBUBBLES, QQBOT, YUANBAO
      - 注意: DISCORD 和 MATTERMOST 枚举存在但无任何适配器代码

9.8.3 删除 gateway/run.py 中 8 个 skill 模块的 lazy import
      - agent/skill_commands (5处), agent/skill_bundles (2处), agent/skill_utils (1处)

9.8.4 删除 gateway/run.py 中 100+ 处 skill 功能引用
      - _skill_slug_from_frontmatter(), _check_unavailable_skill()
      - _has_setup_skill(), _handle_reload_skills_command()
      - 斜杠命令分发(skill resolve/build/load)
      - auto_skill 通道绑定
      - 系统提示词中的技能列表

9.8.5 删除 API 端点
      - gateway/platforms/api_server.py: GET /v1/skills
      - gateway/platforms/api_server.py: cron job schema 中的 skill 字段

9.8.6 清理 gateway/platforms/base.py
      - 删除 MessageEvent.auto_skill 字段
      - 删除 resolve_channel_skills() 函数
      - 删除 channel_skill_bindings 配置解析

9.8.7 简化 GatewayRunner 类 (gateway/run.py)
      - 当前: 19,875 行 → 目标: ~5,000 行
      - 移除: 个人用户功能、已删除平台引用、skill 相关逻辑

9.8.8 清理 gateway/config.py
      - 删除 channel_skill_bindings YAML 配置解析
      - 删除 Platform._missing_() 动态插件平台逻辑(如果 plugins/platforms/ 为空)

9.8.9 更新 gateway/platform_registry.py
      - 清理已删除平台的注册项
```

### 9.9 GitHub Actions删除

```
.github/workflows/build-windows-installer.yml
.github/workflows/deploy-site.yml
.github/workflows/docs-site-checks.yml
.github/workflows/contributor-check.yml
.github/workflows/skills-index-freshness.yml
.github/workflows/skills-index.yml
.github/actions/nix-setup/
.github/pr-screenshots/
```

### 9.10 根目录文件决策

```
batch_runner.py                # ⚠️ 评估 (57KB, 批处理运行器)
trajectory_compressor.py       # ✅ 保留 (65KB, 轨迹压缩, 企业需要)
mini_swe_runner.py             # ❌ 删除 (SWE-bench运行器, 非企业场景)
mcp_serve.py                   # ✅ 保留 (32KB, MCP服务入口点)
hermes_bootstrap.py            # ❌ 删除 (个人安装引导脚本)
toolset_distributions.py       # ✅ 保留 (需清理已删除工具集引用)
utils.py                       # ✅ 保留 (通用工具函数)
hermes_logging.py              # ✅ 保留 (日志系统)
hermes_time.py                 # ✅ 保留 (时间工具)
hermes_state.py                # 🔄 重写 (184KB SQLite → PostgreSQL)
hermes_constants.py            # 🔄 改造 (移除 skill 相关函数)
run_agent.py                   # 🔄 改造 (232KB, 核心入口)
model_tools.py                 # 🔄 改造 (移除已删除工具注册)
toolsets.py                    # 🔄 改造 (移除 browser/skill/discord 等工具集)
cli.py                         # ❌ 删除 (16,057行, 交互式CLI)
```

### 9.11 遗漏模块决策

```
# agent/ 遗漏
agent/secret_sources/          # ❌ 删除 (Bitwarden, 非企业场景)
agent/context_engine.py        # ✅ 保留 (上下文引擎)
agent/conversation_compression.py  # ✅ 保留 (对话压缩)
agent/credential_persistence.py    # ✅ 保留 (凭证持久化)
agent/credential_sources.py        # ✅ 保留 (凭证来源)
agent/async_utils.py           # ✅ 保留 (异步工具)
agent/iteration_budget.py      # ✅ 保留 (迭代预算)
agent/jiter_preload.py         # ✅ 保留 (jiter预加载, __init__.py引用)
agent/memory_provider.py       # ✅ 保留 (记忆提供者基类)
agent/models_dev.py            # ⚠️ 评估 (开发环境模型)
agent/plugin_llm.py            # ✅ 保留 (插件LLM)
agent/process_bootstrap.py     # ✅ 保留 (进程引导)
agent/rate_limit_tracker.py    # ✅ 保留 (速率限制追踪)
agent/runtime_cwd.py           # ✅ 保留 (运行时工作目录)
agent/stream_diag.py           # ❌ 删除 (流诊断, 调试工具)
agent/think_scrubber.py        # ✅ 保留 (thinking清理)
agent/tool_result_classification.py  # ✅ 保留 (工具结果分类)
agent/web_search_provider.py   # ✅ 保留 (Web搜索提供者基类)
agent/web_search_registry.py   # ✅ 保留 (Web搜索注册表)

# 其他目录
acp_adapter/ (10文件)          # ❌ 删除 (非标准协议，非OpenAI/Anthropic)
acp_registry/ (2文件)          # ❌ 删除 (随 acp_adapter)
cron/ (jobs.py 48KB + scheduler.py 96KB)  # 🔄 重写 (替换为 Celery/APScheduler)
providers/ (3文件)             # ✅ 保留 (provider发现机制)
scripts/ (25+文件)             # 🔄 需逐文件审查 (删除Windows安装/平台特定脚本)
web/ (72文件, React/TS)       # ⚠️ 评估 (企业 Dashboard 是否复用或重写)
hermes_cli/dashboard_auth/ (11文件)  # ⚠️ 评估 (Web Dashboard 认证中间件)
hermes_cli/proxy/ (6文件)     # ⚠️ 评估 (API代理, 可能改造保留)
docker/                        # ✅ 保留+改造 (分析现有配置)
```

### 9.12 插件补充删除

```
# 9.7 中已列出但需确认的补充
plugins/image_gen/ (5个提供商)  # ❌ 全部删除 (fal, krea, openai, openai-codex, xai)
plugins/spotify/                # ❌ 删除
plugins/kanban/dashboard/       # ❌ 删除 (含前端资源 dist/index.js, dist/style.css)
plugins/disk-cleanup/           # ❌ 删除 (非企业场景)
plugins/hermes-achievements/    # ❌ 删除 (个人成就系统)
plugins/security-guidance/      # ❌ 删除 (安全指引, 非企业核心)

# 保留的插件
plugins/memory/                 # ✅ 保留 (知识库基础, 企业RAG需要)
plugins/web/                    # ✅ 保留 (Web搜索, 企业核心功能)
plugins/observability/          # ✅ 保留 (Langfuse, 可观测性)
plugins/context_engine/         # ✅ 保留
plugins/dashboard_auth/         # ⚠️ 评估 (如果保留 web/ Dashboard)
```

---

## 10. 改造阶段计划

### 第0阶段: 准备 (2周)

```
0.1 确认当前代码可运行
  - 验证: python -c "from run_agent import AIAgent; print('OK')"
  - 验证: python -c "from model_tools import get_tool_definitions; print('OK')"

0.2 建立git checkpoint
  - git tag pre-enterprise-cleanup

0.3 创建enterprise/目录骨架

0.4 分析现有 Docker 配置
  - 评估现有 Dockerfile (19KB) 是否可直接用于企业部署
  - 评估 docker-compose.yml 的改造范围
  - 确认 docker-compose.windows.yml 可删除
  - 审查 docker/ 目录内容
```

### 第1阶段: 安全清理 (4-5周) [更新: 原估算 3-4周, 实际耦合范围更大]

```
1.1 删除桌面应用/TUI/文档 (低风险, 2天)
    apps/ website/ ui-tui/ tui_gateway/ .github/

1.2 删除Skills系统 (高风险, 2周) [原估算1周, 实际耦合50+文件]
    - 替换prompt_builder.py中build_skills_system_prompt()为空
    - 删除skills/ optional-skills/目录
    - 删除agent/skill_*.py (4个)
    - 删除tools/skill*.py (8个)
    - 清理 agent/ 中 8 个文件引用
    - 清理 tools/ 中 23 个文件引用
    - 清理 gateway/ 中 5 个文件引用 (含100+处 gateway/run.py 引用)
    - 清理 hermes_cli/ 中 10+ 个文件引用
    - 重写 agent/background_review.py (删除 ~50%+ skill 代码)
    - 废弃 hermes_cli/plugins.py register_skill() API
    - 清理 hermes_constants.py 和 model_tools.py

1.3 删除工具(中风险, 3天)
    - 删除非企业工具文件
    - 更新model_tools.py和tools/__init__.py
    - 更新toolsets.py (移除 browser/skill/discord/homeassistant 等工具集)

1.4 删除Agent子模块(中风险, 3天)
    - 删除image_gen/transcription/tts相关模块
    - 删除lsp/lmstudio/copilot_acp/codex_runtime
    - 删除agent/secret_sources/ (Bitwarden)
    - 检查agent/内cross-import

1.5 简化Gateway和CLI (高风险, 1.5周) [原估算1周]
    - 清理gateway/config.py Platform枚举 (20→5个)
    - 删除gateway/run.py中12处僵尸导入
    - 删除gateway/run.py中100+处skill引用
    - 简化GatewayRunner类 (19,875行 → ~5,000行)
    - 删除cli.py和大量hermes_cli模块 (约40个文件)
    - 简化hermes_cli/main.py

1.6 删除协议层(低风险, 2天)
    - 删除codex_app_server* 传输层
    - 删除bedrock引用
    - 重命名 codex_responses_adapter.py → responses_adapter.py
    - 清理函数名 (_preflight_codex_* → _preflight_responses_*)
```

### 第2阶段: 核心重构 (6周)

```
2.1 数据层改造 (2周)
    PostgreSQL + SQLAlchemy 2.0 + Alembic
    数据模型: tenants, users, roles, permissions, sessions, audit_logs

2.2 认证授权系统 (1周)
    JWT/OAuth认证, RBAC权限中间件, 租户隔离

2.3 多模型路由器 (2周)
    模型能力注册表, 任务分类器, Planner-Executor分离, 等价映射表

2.4 REST API层 (1周)
    FastAPI: /v1/chat/completions, /v1/sessions, /v1/knowledge-bases
```

### 第3阶段: 企业特性 (8周)

```
3.1 审计日志系统 (1周)
3.2 监控面板 (2周)
3.3 对话分析/标注/回归评估 (2周)
3.4 知识库/RAG系统 (2周)
3.5 工作流引擎 (1周)
```

### 第4阶段: 部署交付 (3周)

```
4.1 Docker Compose生产配置
4.2 安全加固(TLS/SSL, 网络隔离, 速率限制)
4.3 文档(部署/API/运维/快速开始)
```

---

## 11. 目标企业架构

```
┌─────────────────────────────────────────────────────────────────┐
│                    企业级 Hermes Agent 平台                        │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  接入层: REST API (FastAPI) │ WebSocket │ Webhook (Feishu/WeCom) │
│                                                                 │
│  认证层: JWT/OAuth │ RBAC │ 租户隔离 │ 审计日志                  │
│                                                                 │
│  编排层:                                                         │
│    ┌──────────────────────────────────────┐                     │
│    │ 多模型路由器                           │                     │
│    │  推理模型(opus-4-8) → 计划 → 执行模型(haiku-4-5)            │
│    │  隐式切换: 等价模型自动failover        │                     │
│    └──────────────────────────────────────┘                     │
│    ┌──────────────────────────────────────┐                     │
│    │ 工作流引擎 (DSL → DAG → 执行)         │                     │
│    └──────────────────────────────────────┘                     │
│                                                                 │
│  核心层: Agent引擎 │ 工具沙箱 │ 上下文管理 │ 知识库(RAG)          │
│                                                                 │
│  数据层: PostgreSQL │ Redis │ pgvector │ MinIO                   │
│                                                                 │
│  可观测性: Prometheus │ Grafana │ OpenTelemetry │ ELK            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

> **文档版本**: 2.1 (基于实际代码深度阅读 + 交叉验证)
> **更新日志**:
> - 2.0: 初始版本, 明确协议约束, Skills耦合分析, 逐文件工具决策
> - 2.1: 代码交叉验证修复
>   - 修正: agent/codex_runtime.py 从"部分删除"改为"完整删除"
>   - 修正: Platform枚举值数量 (20个, 含LOCAL) 
>   - 修正: Skills耦合范围从36个→50+个文件
>   - 修正: 时间估算从3-6月→3.5-6.5月
>   - 新增: Gateway僵尸导入警告 (12处)
>   - 新增: 9.8 Gateway清理详细子步骤 (9个)
>   - 新增: 9.10 根目录文件决策
>   - 新增: 9.11 遗漏模块决策 (30+模块)
>   - 新增: 9.12 插件补充删除
>   - 新增: 0.4 Docker现状分析
>   - 新增: agent/background_review.py 深度分析 (~50%代码需删除)
>   - 新增: toolsets.py 僵尸引用清理说明
>   - 补充: hermes_cli/plugins.py register_skill() API废弃计划
>   - 补充: codex_responses_adapter.py 重命名建议
