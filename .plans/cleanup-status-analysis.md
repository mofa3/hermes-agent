# 代码清理状态分析

**日期**: 2026-06-09 | **更新**: 2026-06-09 (第二轮删减)
**基准**: project-clean-plan.md + enterprise-transformation-plan.md
**当前分支**: clean-harness-fix | **对比基准**: main

---

## 一、已完成 ✅（计划标记删除，已不存在）

```
skills/ optional-skills/ apps/ website/ ui-tui/
acp_adapter/ acp_registry/ tests/ plugins/
skill_utils skill_bundles skill_commands skill_preprocessing
skill_manager_tool skills_tool skill_provenance skill_usage ...
xai_http.py curator.py skills_config.py skills_hub.py
```

### 2026-06-09 第二轮删减 (26 文件)

```
hermes_cli/:
  copilot_auth.py, dingtalk_auth.py, codex_models.py
  codex_runtime_plugin_migration.py, codex_runtime_switch.py, xai_retirement.py
  voice.py, bundles.py, profile_describer.py, profile_distribution.py

agent/:
  image_gen_provider.py, image_gen_registry.py, image_routing.py
  transcription_provider.py, transcription_registry.py
  tts_provider.py, tts_registry.py

tools/:
  homeassistant_tool.py, image_generation_tool.py
  transcription_tools.py, tts_tool.py, voice_mode.py
  neutts_synth.py, fal_common.py, yuanbao_tools.py, mixture_of_agents_tool.py
```

---

## 二、尚未清理 ❌（计划标记删除，仍存在）

### 2.1 hermes_cli/ — 28 文件，~24,000 行

| 类别 | 文件 | 总行数 | 原因 |
|------|------|--------|------|
| **交互式 CLI** | curses_ui, banner, clipboard, claw, goals, skin_engine, tips | 5,268 | 企业用 API，非 TUI |
| **个人功能** | portal_cli, oneshot, nous_account, nous_subscription | 2,374 | Nous Portal 特定 |
| **平台特定** | gateway_windows, psutil_android | 1,265 | 仅 Linux/Docker 部署 |
| **Kanban** | kanban, kanban_db, kanban_decompose, kanban_diagnostics, kanban_specify, kanban_swarm | 13,335 | 个人看板工具 |
| **消息平台 CLI** | telegram_managed_bot, slack_cli | 517 | 计划删除平台 |
| **工具类** | backup, relaunch, completion, colors, dump, migrate, inventory, uninstall, browser_connect, container_boot, partial_compress | 4,087 | 非企业场景 |

### 2.2 agent/ — 13 文件 + 2 子目录，~5,800 行

| 类别 | 文件 | 行数 |
|------|------|------|
| **非标准协议** | codex_runtime, copilot_acp_client | 1,221 |
| **LM Studio** | lmstudio_reasoning | 48 |
| **个人功能** | manual_compression_feedback, markdown_tables, subdirectory_hints, portal_tags, nous_rate_guard, stream_diag | 1,297 |
| **LSP 子目录** | 11 文件 | ~4,300 |
| **secret_sources/** | bitwarden.py | 660 |

### 2.3 agent/transports/ — 4 文件，~1,790 行

| 文件 | 行数 | 原因 |
|------|------|------|
| `codex_app_server.py` | 399 | Codex CLI 二进制协议 |
| `codex_app_server_session.py` | 846 | 同上 |
| `codex_event_projector.py` | 312 | 同上 |
| `hermes_tools_mcp_server.py` | 233 | 非传输层 |

### 2.4 tools/ — 6 文件，~4,700 行

| 类别 | 文件 | 行数 |
|------|------|------|
| **消息平台** | discord_tool, send_message_tool | 2,742 |
| **看板** | kanban_tools | 1,431 |
| **飞书文档** | feishu_doc_tool, feishu_drive_tool | 569 |

### 2.5 根目录 — 2 文件，~860 行

| 文件 | 行数 | 原因 |
|------|------|------|
| `mini_swe_runner.py` | 731 | SWE-bench 运行器，非企业场景 |
| `hermes_bootstrap.py` | 129 | 个人安装引导脚本 |

### 2.6 目录级 — 9 个目录，~2MB

| 目录 | 大小 | 原因 |
|------|------|------|
| `optional-mcps/` | 8KB | MCP 示例 |
| `tui_gateway/` | 392KB | 已删 TUI 的网关 |
| `nix/` | 136KB | 非 Docker 部署 |
| `packaging/` | 8KB | 非 Docker 打包 |
| `datagen-config-examples/` | 16KB | 数据示例 |
| `infographic/` | 1.1MB | 信息图 |
| `assets/` | 16KB | 静态资源 |
| `locales/` | 52KB | i18n |
| `.github/` | 312KB | 29 个 Actions 文件 |

---

## 三、僵尸引用（文件存在但引用不存在的东西）

### 3.1 gateway/run.py — 12 个僵尸导入

```python
# 文件不存在，import 必抛异常
telegram slack signal homeassistant email sms
dingtalk weixin matrix bluebubbles qqbot yuanbao
```

### 3.2 toolsets.py — ~25 个僵尸工具集

```
browser, skills, homeassistant, kanban, discord, discord_admin,
yuanbao, feishu_doc, feishu_drive, spotify,
hermes-acp, hermes-telegram, hermes-discord, hermes-slack,
hermes-signal, hermes-bluebubbles, hermes-homeassistant,
hermes-email, hermes-mattermost, hermes-matrix,
hermes-dingtalk, hermes-weixin, hermes-qqbot, hermes-yuanbao, hermes-sms
```

### 3.3 gateway/config.py — Platform 枚举

```python
# 20 个枚举值，仅 5 个有实际适配器 (API_SERVER, WEBHOOK, FEISHU, WECOM, WECOM_CALLBACK)
TELEGRAM, DISCORD, SLACK, SIGNAL, MATTERMOST, MATRIX,
HOMEASSISTANT, EMAIL, SMS, DINGTALK, WEIXIN, BLUEBUBBLES,
QQBOT, YUANBAO  # 均无对应适配器文件
```

---

## 四、汇总统计

| 层级 | 待清理文件 | 待清理行数 | 风险 |
|------|-----------|-----------|------|
| hermes_cli/ | 28 文件 | ~24,000 | 中（需验证无 runtime import 级联） |
| agent/ | 13 文件 + 2 目录 | ~5,800 | 高（核心路径交叉引用） |
| tools/ | 6 文件 | ~4,700 | 中（工具注册需同步清理 toolsets.py） |
| agent/transports/ | 4 文件 | ~1,790 | 低 |
| 根目录 | 2 文件 | ~860 | 低 |
| 目录删除 | 9 个 | ~2MB | 低 |
| 僵尸引用 | toolsets/gateway | — | 低（已在 try/except 内） |
| **总计** | **~53 文件 + 9 目录** | **~37,000 行** | |

> 已删减: 从 80 文件/60,000 行 → 53 文件/37,000 行 (-27 文件, -23,000 行)

---

## 五、建议清理顺序

```
第 1 步（低风险）: 目录删除 + 根目录文件
  → optional-mcps, tui_gateway, nix, packaging, datagen-config-examples,
    infographic, assets, locales, .github
  → mini_swe_runner.py, hermes_bootstrap.py

第 2 步（低风险）: agent/transports/ 非标准协议
  → codex_app_server.py, codex_app_server_session.py,
    codex_event_projector.py, hermes_tools_mcp_server.py

第 3 步（中风险）: tools/ 非企业工具
  → 16 个工具文件 + toolsets.py 僵尸引用清理

第 4 步（中风险）: hermes_cli/ 非企业模块
  → 38 个文件（需逐文件验证无顶层 import 级联）

第 5 步（高风险）: agent/ 子模块
  → 20 文件 + lsp/ + secret_sources/

第 6 步（低风险）: 僵尸引用清理
  → gateway/run.py + gateway/config.py Platform 枚举
```

---

> **下一步**: 确认后从第 1 步开始执行，每步完成后验证 `python -c "import hermes_cli.main"` 等关键模块可导入。
