# Hermes Agent 项目全面扫描分析报告

> **分析日期**: 2026-06-09
> **当前分支**: clean-harness-fix
> **基准分支**: main
> **项目来源**: Nous Research Hermes Agent v0.16.0
> **总文件数**: 521 (不含 .git/node_modules/__pycache__ 等)

---

## 1. 项目整体结构概览

### 1.1 目录结构

```
hermes-agent/
├── agent/                  # 核心 Agent 逻辑（37个文件）
│   ├── transports/         # 传输层适配器（6个文件）
│   ├── lsp/                # LSP 集成（10个文件）
│   └── secret_sources/     # 外部密钥源（2个文件）
├── tools/                  # 工具系统（47个文件）
│   ├── environments/       # 执行环境后端（11个文件）
│   └── computer_use/       # 计算机操作工具（5个文件）
├── hermes_cli/             # CLI/服务端层（81个文件）
│   ├── dashboard_auth/     # 仪表盘认证（11个文件）
│   ├── proxy/              # 本地代理子系统（5个文件）
│   └── web_dist/           # 前端构建产物
├── gateway/                # 多平台消息网关（22个文件）
│   └── platforms/          # 平台适配器
├── web/                    # React 前端（72个文件）
│   └── src/
│       ├── components/     # UI 组件
│       ├── pages/          # 页面
│       ├── contexts/       # React Context
│       ├── hooks/          # 自定义钩子
│       ├── i18n/           # 国际化
│       ├── lib/            # 工具库
│       ├── themes/         # 主题系统
│       └── plugins/        # 插件系统
├── docker/                 # Docker 配置（4个文件 + s6服务）
├── providers/              # 提供商注册表（3个文件）
├── cron/                   # 定时任务系统（3个文件）
├── scripts/                # 工具脚本（24个文件）
├── docs/                   # 文档（5个文件）
├── .plans/                 # 规划文档（4个文件）
└── 根目录配置              # Dockerfile, pyproject.toml 等
```

### 1.2 当前分支变更状态

当前 `clean-harness-fix` 分支已修改的文件：
- `agent/auxiliary_client.py` — 微小修改
- `hermes_cli/web_server.py` — Skills 相关 API 移除
- `web/src/lib/api.ts` — Skills API 调用移除
- `web/src/pages/ModelsPage.tsx` — 微小修改
- `web/src/pages/SkillsPage.tsx` — Skills 页面大幅精简
- `web/src/pages/SystemPage.tsx` — 微小修改
- `scripts/build_skills_index.py` — 已删除
- `.plans/cleanup-status-analysis.md` — 已删除
- `启动.txt` — 修改

---

## 2. 模块分析：核心保留

### 2.1 agent/ 目录 — 全部保留

Agent 核心逻辑层，是企业级 Agent 平台的基石。

| 分类 | 关键文件 | 大小 | 角色 |
|------|---------|------|------|
| 编排核心 | `agent_init.py` | 84KB | Agent 初始化，多提供商解析，凭证池 |
| 编排核心 | `agent_runtime_helpers.py` | 105KB | 运行时方法，凭证恢复，轨迹转换 |
| 编排核心 | `auxiliary_client.py` | 255KB | 辅助 LLM 路由器，7层 fallback 链 |
| 编排核心 | `conversation_loop.py` | 265KB | 对话循环驱动，流式处理，工具分发 |
| 上下文管理 | `context_compressor.py` | 97KB | 自动上下文窗口压缩 |
| 上下文管理 | `context_engine.py` | 9KB | 可插拔上下文引擎 ABC |
| 提示构建 | `prompt_builder.py` | 74KB | 系统提示组装，威胁注入扫描 |
| 工具执行 | `tool_executor.py` | 61KB | 顺序/并发工具调用分发 |
| 工具执行 | `tool_guardrails.py` | 18KB | 工具调用循环防护控制器 |
| 传输层 | `transports/` | — | OpenAI/Anthropic/Responses 协议适配 |
| 凭证管理 | `credential_pool.py` | 100KB | 15+ 源的持久多凭证池 |
| 模型定价 | `model_metadata.py` | 81KB | 模型元数据，上下文长度解析 |
| 模型定价 | `models_dev.py` | 26KB | models.dev 注册表（109+ 提供商） |
| 错误处理 | `error_classifier.py` | 53KB | 结构化 API 错误分类（20+ 原因） |
| 安全 | `file_safety.py` | 26KB | 敏感路径写保护 |
| 安全 | `redact.py` | 20KB | 密钥/令牌脱敏 |
| 分析 | `insights.py` | 39KB | 会话洞察引擎 |
| 分析 | `account_usage.py` | 21KB | 提供商账户用量查询 |

**结论：agent/ 目录 37 个文件全部保留。** 所有文件均为生产级质量，无个人用途功能。

### 2.2 tools/ 目录 — 大部分保留，少量移除

#### 保留（核心基础设施和工具）

| 分类 | 文件 | 原因 |
|------|------|------|
| 基础设施 | `registry.py`, `__init__.py` | 工具注册表核心 |
| 基础设施 | `budget_config.py`, `tool_result_storage.py` | 上下文窗口管理 |
| 基础设施 | `tool_search.py`, `tool_output_limits.py` | 工具发现/限制 |
| 基础设施 | `lazy_deps.py`, `debug_helpers.py` | 依赖管理/调试 |
| 基础设施 | `interrupt.py`, `ansi_strip.py` | 信号/ANSI 处理 |
| 基础设施 | `binary_extensions.py`, `fuzzy_match.py` | 文件类型/模糊匹配 |
| 基础设施 | `schema_sanitizer.py`, `slash_confirm.py` | Schema 清理/确认 |
| 安全 | `threat_patterns.py`, `tirith_security.py` | 注入检测/MCP 安全 |
| 安全 | `url_safety.py`, `website_policy.py` | SSRF 防护 |
| 安全 | `path_security.py`, `credential_files.py` | 路径安全/凭证文件 |
| 安全 | `approval.py` | 危险命令审批（73KB） |
| 安全 | `checkpoint_manager.py` | 透明 git 快照 |
| Agent 工具 | `terminal_tool.py` | Shell 执行（114KB） |
| Agent 工具 | `file_tools.py`, `file_operations.py` | 文件读写/搜索 |
| Agent 工具 | `file_state.py` | 文件状态跟踪 |
| Agent 工具 | `web_tools.py` | 网页搜索/提取 |
| Agent 工具 | `vision_tools.py` | 图像分析 |
| Agent 工具 | `memory_tool.py` | 持久记忆（MEMORY.md） |
| Agent 工具 | `todo_tool.py` | 会话内任务列表 |
| Agent 工具 | `session_search_tool.py` | FTS5 对话搜索 |
| Agent 工具 | `code_execution_tool.py` | 程序化工具调用（74KB） |
| Agent 工具 | `computer_use_tool.py` + `computer_use/` | 桌面自动化 |
| 编排 | `delegate_tool.py` | 子代理生成（120KB） |
| 编排 | `kanban_tools.py` | Kanban 看板（55KB） |
| 编排 | `send_message_tool.py` | 跨平台消息（78KB） |
| 编排 | `cronjob_tools.py` | 定时任务（42KB） |
| UX | `clarify_tool.py`, `clarify_gateway.py` | 交互式澄清问题 |
| MCP | `mcp_tool.py` | MCP 客户端（163KB） |
| MCP | `mcp_oauth.py`, `mcp_oauth_manager.py` | MCP OAuth 流程 |
| MCP | `osv_check.py` | MCP 恶意软件检查 |
| 环境 | `environments/` (全部 11 文件) | Docker/SSH/Local/Modal/Daytona/Singularity |

#### 移除（个人用途/窄场景）

| 文件 | 原因 |
|------|------|
| `feishu_doc_tool.py` | 仅飞书/Lark 平台，窄场景 |
| `feishu_drive_tool.py` | 仅飞书/Lark 平台，窄场景 |
| `discord_tool.py` | Discord 非企业通讯工具 |
| `neutts_samples/` | TTS 样本数据 |

**注意：** `__pycache__` 中存在 `homeassistant_tool`、`image_generation_tool`、`transcription_tools`、`tts_tool`、`yuanbao_tools` 的 .pyc 文件 — 如果对应源文件尚存则一并移除。

### 2.3 gateway/ 目录 — 全部保留，精简平台列表

Gateway 是多平台消息中间件，架构企业级：

| 文件 | 角色 |
|------|------|
| `run.py` | 入口点 |
| `session.py` | 会话管理（到期策略、多用户隔离、PII 脱敏） |
| `session_context.py` | 会话上下文注入 |
| `channel_directory.py` | 渠道目录 |
| `pairing.py` | 安全配对（OWASP 级代码授权流程） |
| `delivery.py` | 交付路由 |
| `stream_dispatch.py`, `stream_events.py`, `stream_consumer.py` | 结构化流事件体系 |
| `hooks.py` | 生命周期钩子系统 |
| `shutdown_forensics.py` | 关闭取证（systemd 集成） |
| `mirror.py` | 消息镜像 |
| `platform_registry.py` | 平台注册表 |
| `config.py`, `display_config.py` | 配置 |
| `restart.py`, `runtime_footer.py`, `sticker_cache.py`, `memory_monitor.py`, `status.py`, `slash_access.py` | 基础设施 |

**平台适配器精简方案：**
- **保留**：`api_server.py`、`webhook.py`（标准 REST）、`feishu.py`、`wecom.py`（中国企业标准平台）
- **移除**：Telegram、Discord、Signal、Matrix、Mattermost、BlueBubbles、QQBot、Yuanbao、Home Assistant 等个人用途平台引用

### 2.4 providers/ 目录 — 保留并扩展

提供商注册表是企业多模型融合的基础：
- `base.py`：`ProviderProfile` 数据类
- `__init__.py`：双层注册表（内置 + 用户插件）
- 需扩展：添加 `capability_tags`、`failover_priority` 字段

### 2.5 cron/ 目录 — 保留但需重写存储层

定时任务系统的 API 设计良好，但需将 JSON 文件存储替换为数据库存储。

### 2.6 docker/ 目录 — 全部保留

Docker 配置生产级质量：
- `Dockerfile`：多阶段构建 + s6-overlay 监督
- `docker/main-wrapper.sh`：UID/GID 用户模拟
- `docker/stage2-hook.sh`：初始化、迁移、权限修复
- `docker/cont-init.d/`、`docker/s6-rc.d/`：s6 服务定义

---

## 3. 模块分析：需要清理

### 3.1 hermes_cli/ 目录 — 大幅精简

当前 81 个文件，大量为个人用途的 CLI/TUI 功能。

#### 保留（企业核心）

| 文件 | 角色 |
|------|------|
| `__init__.py` | 版本声明 |
| `main.py` | CLI 入口（13972行） |
| `_parser.py`, `_subprocess_compat.py` | 参数解析/兼容 |
| `config.py` | 中央配置管理（6133行） |
| `env_loader.py` | 环境变量加载 |
| `auth.py` | 提供商认证解析 |
| `dashboard_auth/` (全部 11 文件) | OAuth 仪表盘认证 |
| `web_server.py` | FastAPI 仪表盘服务器（9066行） |
| `providers.py` | 提供商身份（109+ 提供商） |
| `runtime_provider.py` | 运行时提供商解析 |
| `models.py` | 模型目录 |
| `model_catalog.py` | 远程模型目录获取 |
| `model_normalize.py` | 模型名称规范化 |
| `model_switch.py` | 运行时模型切换 |
| `timeouts.py` | 请求超时配置 |
| `gateway.py` | Gateway 子命令（6051行） |
| `kanban.py`, `kanban_db.py` | Kanban 看板系统 |
| `kanban_decompose.py`, `kanban_diagnostics.py` | Kanban 辅助 |
| `kanban_specify.py`, `kanban_swarm.py` | Kanban 辅助 |
| `profiles.py` | 多配置文件管理（企业多租户基础） |
| `service_manager.py` | 服务管理器（systemd/launchd/s6） |
| `container_boot.py` | 容器启动调和 |
| `security_advisories.py` | 安全公告检查 |
| `security_audit.py` | 供应链审计 |
| `secrets_cli.py` | Bitwarden 密钥管理 |
| `secret_prompt.py` | 密钥输入提示 |
| `cron.py` | 定时任务 CLI |
| `webhook.py` | Webhook 管理 |
| `send_cmd.py` | 脚本化消息发送 |
| `fallback_cmd.py`, `fallback_config.py` | 回退提供商管理 |
| `backup.py` | 数据备份/导入 |
| `doctor.py` | 系统诊断 |
| `debug.py`, `dump.py` | 调试/数据导出 |
| `logs.py` | 日志查看 |
| `oneshot.py` | 一次性脚本执行模式 |
| `tools_config.py` | 工具配置（3658行） |
| `azure_detect.py` | Azure 端点检测 |
| `inventory.py` | 提供商/模型清单 |
| `checkpoints.py` | 检查点管理 |
| `mcp_catalog.py`, `mcp_config.py` | MCP 管理 |
| `mcp_picker.py`, `mcp_startup.py` | MCP 交互/启动 |
| `proxy/` (5 文件) | 本地推理代理 |
| `build_info.py` | 构建 SHA 标记 |
| `managed_uv.py` | uv 引导 |
| `dep_ensure.py` | 非 Python 依赖引导 |
| `status.py` | 组件状态展示 |
| `callbacks.py` | 交互式提示回调 |
| `completion.py` | Shell 补全生成 |

#### 移除（个人用途/冗余）

| 文件 | 原因 |
|------|------|
| `banner.py` | CLI 欢迎横幅，仅个人使用 |
| `curses_ui.py` | 交互式 CLI 选择器，仅个人使用 |
| `skin_engine.py` | CLI 皮肤引擎，装饰性 |
| `colors.py` | ANSI 颜色工具，可合并 |
| `cli_output.py` | CLI 输出格式化，可合并 |
| `tips.py` | CLI 提示，装饰性 |
| `clipboard.py` | 剪贴板图片提取，仅桌面使用 |
| `browser_connect.py` | CDP 浏览器连接，仅桌面使用 |
| `pt_input_extras.py` | prompt_toolkit 键位扩展 |
| `relaunch.py` | CLI 自重启，仅 CLI 场景 |
| `session_recap.py` | 会话回顾，装饰性 |
| `partial_compress.py` | 部分压缩边界控制，装饰性 |
| `default_soul.py` | 默认人物模板（11行），无价值 |
| `memory_setup.py` | 记忆提供商交互设置 |
| `setup.py` | 交互式设置向导（3322行），企业用配置管理替代 |
| `goals.py` | 持久会话目标（Ralph loop），个人功能 |
| `platforms.py` | 平台注册表（含大量个人平台），需精简 |
| `plugins.py` | 已废弃的插件系统存根（50行），无功能 |
| `claw.py` | OpenClaw 迁移命令，临时性 |
| `migrate.py` | xAI 模型迁移，临时性 |
| `psutil_android.py` | Android/Termux 兼容，非目标平台 |
| `gateway_windows.py` | Windows gateway 后端，非目标平台 |
| `stdio.py` | Windows 标准IO 配置，非目标平台 |
| `telegram_managed_bot.py` | Telegram 机器人，个人平台 |
| `slack_cli.py` | Slack 集成，可保留但需评估 |
| `pairing.py` | DM 配对管理，gateway 已有 `gateway/pairing.py` |
| `portal_cli.py` | Nous Portal 命令行，非企业需要 |
| `dashboard_register.py` | Nous Portal 仪表盘注册，非企业需要 |
| `nous_account.py` | Nous 账户管理，非企业需要 |
| `nous_subscription.py` | Nous 订阅管理，非企业需要 |
| `prompt_size.py` | 提示大小诊断，开发工具 |

### 3.2 scripts/ 目录 — 仅保留 Docker 相关

| 保留 | 原因 |
|------|------|
| `docker_config_migrate.py` | 容器启动配置迁移 |
| `build_model_catalog.py` | 提供商模型目录构建 |

| 移除 | 原因 |
|------|------|
| `install.sh`, `install.cmd`, `install.ps1` | 系统安装脚本（Docker 部署不需要） |
| `check-windows-footguns.py` | 仅 Windows |
| `install_psutil_android.py` | 仅 Android/Termux |
| `kill_modal.sh` | 仅 Modal 云服务 |
| `setup_open_webui.sh` | 外部集成 |
| `benchmark_browser_eval.py` | 浏览器基准测试（非企业范围） |
| `analyze_livetest.py` | 实时测试分析 |
| `tool_search_livetest.py` | 工具搜索实时测试 |
| `sample_and_compress.py` | 样本压缩（ML 训练数据） |
| `lint_diff.py` | 差异 lint 检查 |
| `contributor_audit.py` | OSS 贡献者审计 |
| `discord-voice-doctor.py` | 仅 Discord |
| `keystroke_diagnostic.py` | 按键诊断 |
| `release.py` | 发布脚本 |
| `run_tests_parallel.py`, `run_tests.sh` | 测试运行器 |
| `hermes-gateway` | 入口 shell 脚本 |
| `lib/node-bootstrap.sh` | Node 引导 |

### 3.3 根目录文件清理

#### 保留

| 文件 | 原因 |
|------|------|
| `Dockerfile` | Docker 构建 |
| `docker-compose.yml` | Docker 编排 |
| `.dockerignore` | Docker 构建排除 |
| `.hadolint.yaml` | Dockerfile lint 配置 |
| `pyproject.toml` | Python 项目配置 |
| `uv.lock` | 依赖锁文件 |
| `setup.py` | 打包配置 |
| `MANIFEST.in` | 打包清单 |
| `LICENSE` | 许可证 |
| `.gitignore`, `.gitattributes` | Git 配置 |
| `.env.example`, `.envrc` | 环境变量模板 |
| `cli-config.yaml.example` | CLI 配置模板 |
| `.mailmap` | Git 贡献者映射 |
| `run_agent.py` | Agent 核心 |
| `cli.py` | CLI 入口 |
| `model_tools.py` | 工具编排 |
| `toolsets.py` | 工具集定义 |
| `hermes_constants.py` | 常量定义 |
| `hermes_state.py` | 会话状态存储 |
| `hermes_logging.py` | 日志系统 |
| `hermes_time.py` | 时区工具 |
| `utils.py` | 通用工具函数 |
| `mcp_serve.py` | MCP 服务器 |

#### 移除

| 文件 | 原因 |
|------|------|
| `batch_runner.py` | ML 训练数据生成工具，非企业运行需要 |
| `trajectory_compressor.py` | ML 训练数据压缩工具，非企业运行需要 |
| `toolset_distributions.py` | 仅 `batch_runner.py` 依赖 |
| `flake.nix`, `flake.lock` | Nix 包管理器配置（非 Docker 部署） |
| `constraints-termux.txt` | Android/Termux 依赖约束 |
| `setup-hermes.sh` | 旧安装脚本 |
| `README.zh-CN.md` | 中文 README（保留英文 `README.md`） |
| `CONTRIBUTING.md` | OSS 贡献指南 |
| `SECURITY.md` | OSS 安全政策 |
| `AGENTS.md` | Agent 上下文文件模板 |
| `hermes-already-has-routines.md` | 旧版说明文档 |
| `启动.txt` | 中文启动说明 |
| `.DS_Store` | macOS 系统文件 |

### 3.4 web/ 目录 — 保留但重新定位

React 前端 72 个文件，当前为个人 Agent 仪表盘，需改造为企业管理控制台。

**保留的核心结构：**
- `package.json`, `vite.config.ts`, `tsconfig*.json` — 构建配置
- `src/components/` — UI 组件库
- `src/pages/` — 页面（精简和重新定位）
- `src/lib/` — 工具库
- `src/i18n/` — 国际化

**需移除：**
- `@react-three/fiber` + `three` + `gsap` — 3D 渲染和动画，企业仪表盘不需要
- 装饰性字体文件（10 个 woff2）— 精简为标准字体
- 个人用途的主题/皮肤相关界面元素

### 3.5 docs/ 目录

| 保留 | 原因 |
|------|------|
| `docs/security/network-egress-isolation.md` | 网络安全文档 |
| `docs/observability/README.md` | 可观测性文档 |

| 移除 | 原因 |
|------|------|
| `docs/hermes-kanban-v1-spec.pdf` | Kanban 个人功能规范 |
| `docs/kanban/multi-gateway.md` | 多 Gateway 配置 |
| `docs/功能模块说明.md` | 中文功能说明 |

### 3.6 .plans/ 目录

| 保留 | 原因 |
|------|------|
| `.plans/project-clean-plan.md` | 项目改造需求文档 |
| `.plans/enterprise-transformation-plan.md` | 企业改造蓝图 |

| 移除 | 原因 |
|------|------|
| `.plans/openai-api-server.md` | 已实现的历史设计文档 |
| `.plans/streaming-support.md` | 已实现的历史设计文档 |

---

## 4. 跨模块依赖关系分析

### 4.1 移除 batch_runner.py 的影响链

```
batch_runner.py
├── import run_agent (AIAgent)          → 保留
├── import toolset_distributions         → 一起移除
└── 无其他文件导入 batch_runner          → 安全移除
```

### 4.2 移除 trajectory_compressor.py 的影响链

```
trajectory_compressor.py
├── import auxiliary_client             → 保留
├── import utils                         → 保留
├── import hermes_constants              → 保留
└── 无其他文件导入 trajectory_compressor → 安全移除
```

### 4.3 移除 feishu/discord 工具的影响链

```
tools/feishu_doc_tool.py
├── 被 send_message_tool.py 引用（飞书消息回复中读取文档）
└── 移除后需清理 send_message_tool 中的引用

tools/feishu_drive_tool.py
├── 被 gateway/platforms/feishu.py 引用（飞书文档评论）
└── 移除后需清理飞书平台的引用

tools/discord_tool.py
├── 注册到工具注册表（仅 DISCORD_BOT_TOKEN 存在时可见）
└── 无核心依赖，可安全移除
```

### 4.4 移除個人平台适配器的影響鏈

gateway/platforms/ 中存在 12 个"僵尸导入"（引用了不存在的适配器文件）：
- Telegram, Signal, Matrix, Mattermost, BlueBubbles, QQBot, Yuanbao, Home Assistant 等
- 这些平台枚举在 `platform_registry.py` 中存在但实际适配器代码已缺失
- 清理方案：精简 `PLATFORM_REGISTRY` 枚举，仅保留企业相关平台

---

## 5. 实施计划

### 阶段 1：安全移除（无依赖风险）

删除以下无其他模块依赖的文件/目录：

1. **ML 训练数据工具**：
   - `batch_runner.py`
   - `trajectory_compressor.py`
   - `toolset_distributions.py`

2. **非 Docker 部署配置**：
   - `flake.nix`, `flake.lock`
   - `constraints-termux.txt`
   - `setup-hermes.sh`

3. **个人用途脚本**（scripts/ 目录 20+ 文件）

4. **冗余文档**：
   - `README.zh-CN.md`, `CONTRIBUTING.md`, `SECURITY.md`, `AGENTS.md`
   - `hermes-already-has-routines.md`, `启动.txt`
   - `docs/` 中 3 个非企业文档
   - `.plans/` 中 2 个历史文档

### 阶段 2：个人用途工具移除

删除个人用途/窄场景工具：

1. **hermes_cli/ 装饰性文件**（20+ 文件）：
   - `banner.py`, `curses_ui.py`, `skin_engine.py`, `colors.py`, `cli_output.py`
   - `tips.py`, `clipboard.py`, `browser_connect.py`
   - `pt_input_extras.py`, `relaunch.py`, `session_recap.py`
   - `partial_compress.py`, `default_soul.py`
   - `memory_setup.py`, `setup.py`, `goals.py`
   - `plugins.py`, `claw.py`, `migrate.py`
   - `psutil_android.py`, `gateway_windows.py`, `stdio.py`
   - `telegram_managed_bot.py`, `pairing.py`
   - `portal_cli.py`, `dashboard_register.py`
   - `nous_account.py`, `nous_subscription.py`
   - `prompt_size.py`

2. **tools/ 个人用途工具**：
   - `feishu_doc_tool.py`, `feishu_drive_tool.py`, `discord_tool.py`
   - `neutts_samples/`

3. **清理 __pycache__ 中残留的 .pyc 文件**

### 阶段 3：平台适配器精简

1. **精简 `hermes_cli/platforms.py`** — 仅保留企业平台
2. **清理 gateway/platforms/ 中的僵尸导入**
3. **清理 `slack_cli.py`** — 如不需要则移除

### 阶段 4：Web 前端精简

1. **移除 3D/动画依赖**：`@react-three/fiber`, `three`, `gsap`
2. **精简字体文件**：从 10 个 woff2 减少到 2-3 个
3. **移除个人用途页面**（如有）
4. **重新定位为企业管理控制台**

### 阶段 5：企业功能改造（需新增代码）

此阶段为功能添加，不在本文档详细展开：

1. **数据库迁移**：SQLite → PostgreSQL + SQLAlchemy + Alembic
2. **多模型路由器**：Planner-Executor 编排，等价模型映射
3. **RBAC 系统**：角色/权限模型 + API 中间件
4. **审计日志**：数据库审计轨迹 + 不可篡改存储
5. **Docker Compose 生产编排**：添加 Redis、PostgreSQL、健康检查
6. **Web 仪表盘企业功能**：租户管理、角色管理、审计查看器

---

## 6. 风险注意事项

### 6.1 删除文件前必须验证

1. **使用 `rg` 全局搜索引用**：删除前确认无其他模块导入目标文件
2. **运行现有测试套件**：确保核心功能不受影响
3. **检查 gateway/platforms/ 的僵尸导入**：某些枚举值引用的适配器文件可能已不存在，清理时注意完整性

### 6.2 关键保护文件

以下文件为项目核心，任何情况下均不可删除：

- `agent/` 目录全部文件
- `tools/registry.py`, `tools/terminal_tool.py`, `tools/file_operations.py`
- `tools/web_tools.py`, `tools/send_message_tool.py`, `tools/delegate_tool.py`
- `tools/cronjob_tools.py`, `tools/kanban_tools.py`, `tools/mcp_tool.py`
- `gateway/` 目录全部文件
- `hermes_cli/main.py`, `hermes_cli/config.py`, `hermes_cli/auth.py`
- `hermes_cli/web_server.py`, `hermes_cli/dashboard_auth/`
- `hermes_cli/providers.py`, `hermes_cli/runtime_provider.py`
- `cron/` 目录全部文件
- `providers/` 目录全部文件
- `docker/` 目录全部文件
- 根目录 `run_agent.py`, `model_tools.py`, `toolsets.py`, `hermes_state.py`
- 根目录 `hermes_constants.py`, `hermes_logging.py`, `utils.py`

### 6.3 统计总结

| 类别 | 文件数（约） |
|------|------------|
| 项目总文件 | 521 |
| 计划保留 | ~280 |
| 计划移除 | ~200 |
| 需改造（保留但修改） | ~40 |

---

## 附录 A：agent/ 目录完整文件清单

```
agent/__init__.py              — jiter 预加载
agent/agent_init.py            — Agent 初始化（84KB）
agent/agent_runtime_helpers.py — 运行时辅助方法（105KB）
agent/auxiliary_client.py      — 辅助 LLM 路由器（255KB）
agent/conversation_loop.py     — 对话循环驱动（265KB）
agent/conversation_compression.py — 压缩生命周期管理（38KB）
agent/context_compressor.py    — 上下文压缩器（97KB）
agent/context_engine.py        — 上下文引擎 ABC（9KB）
agent/context_references.py    — @file/@folder 引用解析（17KB）
agent/manual_compression_feedback.py — 手动压缩反馈（2KB）
agent/prompt_builder.py        — 系统提示组装（74KB）
agent/system_prompt.py         — 系统提示部件构建（19KB）
agent/tool_executor.py         — 工具调用执行器（61KB）
agent/tool_dispatch_helpers.py — 工具分发辅助（15KB）
agent/tool_guardrails.py       — 工具调用防护（18KB）
agent/tool_result_classification.py — 工具结果分类（1KB）
agent/codex_responses_adapter.py — OpenAI Responses API 适配（58KB）
agent/anthropic_adapter.py     — Anthropic 适配器（97KB）
agent/chat_completion_helpers.py — Chat Completions 辅助（116KB）
agent/credential_pool.py       — 多凭证池（100KB）
agent/credential_persistence.py — 凭证持久化（5KB）
agent/credential_sources.py    — 凭证源管理（19KB）
agent/memory_manager.py        — 记忆管理器（25KB）
agent/memory_provider.py       — 记忆提供商 ABC（12KB）
agent/model_metadata.py        — 模型元数据（81KB）
agent/models_dev.py            — models.dev 注册表（26KB）
agent/usage_pricing.py         — 用量定价估算（34KB）
agent/display.py               — CLI 展示（40KB）
agent/i18n.py                  — 国际化（10KB）
agent/account_usage.py         — 账户用量查询（21KB）
agent/credits_tracker.py       — 积分跟踪（34KB）
agent/error_classifier.py      — API 错误分类（53KB）
agent/insights.py              — 会话洞察（39KB）
agent/rate_limit_tracker.py    — 速率限制跟踪（8KB）
agent/nous_rate_guard.py       — 跨会话速率防护（11KB）
agent/stream_diag.py           — 流诊断（10KB）
agent/file_safety.py           — 文件安全规则（26KB）
agent/redact.py                — 密钥脱敏（20KB）
agent/message_sanitization.py  — 消息清理（18KB）
agent/portal_tags.py           — 门户请求标签（2KB）
agent/trajectory.py            — 轨迹保存（2KB）
agent/retry_utils.py           — 抖动退避（2KB）
agent/iteration_budget.py      — 迭代预算（2KB）
agent/jiter_preload.py         — jiter 预加载（1KB）
agent/async_utils.py           — 异步工具（3KB）
agent/process_bootstrap.py     — 进程引导（5KB）
agent/runtime_cwd.py           — 运行时工作目录（2KB）
agent/subdirectory_hints.py    — 子目录提示发现（10KB）
agent/think_scrubber.py        — 思考标记清理（15KB）
agent/title_generator.py       — 会话标题生成（6KB）
agent/markdown_tables.py       — Markdown 表格对齐（10KB）
agent/shell_hooks.py           — Shell 脚本钩子（30KB）
agent/web_search_provider.py   — 网页搜索提供商
agent/web_search_registry.py   — 网页搜索注册表
agent/prompt_caching.py        — 提示缓存策略
```

## 附录 B：tools/ 目录完整文件清单

```
tools/__init__.py               — 包初始化
tools/registry.py               — 工具注册表核心
tools/budget_config.py          — 预算配置
tools/tool_backend_helpers.py   — 后端选择辅助
tools/tool_result_storage.py    — 3 层结果持久化
tools/tool_search.py            — 工具搜索
tools/tool_output_limits.py     — 输出限制
tools/lazy_deps.py              — 懒加载依赖
tools/debug_helpers.py          — 调试辅助
tools/interrupt.py              — 中断信号
tools/ansi_strip.py             — ANSI 清理
tools/binary_extensions.py      — 二进制扩展名
tools/fuzzy_match.py            — 模糊匹配
tools/schema_sanitizer.py       — Schema 清理
tools/slash_confirm.py          — 斜杠命令确认
tools/env_passthrough.py        — 环境传递
tools/env_probe.py              — 环境探测
tools/path_security.py          — 路径安全
tools/thread_context.py         — 线程上下文
tools/terminal_tool.py          — 终端工具（114KB）
tools/file_tools.py             — 文件工具（71KB）
tools/file_operations.py        — 文件操作（100KB）
tools/file_state.py             — 文件状态
tools/web_tools.py              — 网页搜索/提取（56KB）
tools/vision_tools.py           — 图像分析（63KB）
tools/memory_tool.py            — 持久记忆
tools/todo_tool.py              — 任务列表
tools/session_search_tool.py    — 对话搜索
tools/code_execution_tool.py    — 程序化工具调用（74KB）
tools/computer_use_tool.py      — 计算机操作（shim）
tools/computer_use/             — 计算机操作包
tools/checkpoint_manager.py     — 检查点管理（60KB）
tools/process_registry.py       — 进程注册表（69KB）
tools/threat_patterns.py        — 威胁模式检测
tools/tirith_security.py        — MCP 安全策略（31KB）
tools/url_safety.py             — URL 安全/SSRF 防护
tools/website_policy.py         — 网站策略
tools/approval.py               — 审批系统（73KB）
tools/delegate_tool.py          — 子代理委托（120KB）
tools/kanban_tools.py           — Kanban 看板（55KB）
tools/send_message_tool.py      — 跨平台消息（78KB）
tools/cronjob_tools.py          — 定时任务（42KB）
tools/clarify_tool.py           — 交互式澄清
tools/clarify_gateway.py        — Gateway 澄清原语
tools/mcp_tool.py               — MCP 客户端（163KB）
tools/mcp_oauth.py              — MCP OAuth（30KB）
tools/mcp_oauth_manager.py      — MCP OAuth 管理（26KB）
tools/osv_check.py              — OSV 恶意软件检查
tools/managed_tool_gateway.py   — 托管工具网关（6KB）
tools/openrouter_client.py      — OpenRouter 客户端
tools/patch_parser.py           — Diff 解析（23KB）
tools/credential_files.py       — 凭证文件管理（14KB）
tools/feishu_doc_tool.py        — ⛔ 移除
tools/feishu_drive_tool.py      — ⛔ 移除
tools/discord_tool.py           — ⛔ 移除
tools/neutts_samples/           — ⛔ 移除
tools/environments/__init__.py  — 环境后端导出
tools/environments/base.py      — 环境 ABC（37KB）
tools/environments/local.py     — 本地执行（28KB）
tools/environments/docker.py    — Docker 沙箱（55KB）
tools/environments/ssh.py       — SSH 远程（13KB）
tools/environments/modal.py     — Modal 云沙箱（17KB）
tools/environments/managed_modal.py — 托管 Modal（10KB）
tools/environments/modal_utils.py — Modal 工具（6KB）
tools/environments/singularity.py — Singularity 容器（9KB）
tools/environments/daytona.py   — Daytona 云（10KB）
tools/environments/file_sync.py — 文件同步（16KB）
```
