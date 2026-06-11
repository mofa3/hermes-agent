# 死代码清理记录

> 生成日期：2026-06-11  
> 分支：clean-harness-fix  
> 说明：从 main 分支迁移代码后，通过单元测试过程发现的死代码残留

---

## 1. 已删除的测试文件（对应源模块不存在）

### 1.1 Browser 浏览器工具集（已删除）
主分支中 `browser` 工具集已被完全删除，以下测试文件因引用不存在的模块被移除：

| 测试文件 | 引用死模块 |
|---------|-----------|
| `tests/tools/test_browser_camofox.py` | `tools.browser_camofox` ❌ |
| `tests/tools/test_browser_camofox_state.py` | `tools.browser_camofox_state` ❌ |
| `tests/tools/test_browser_camofox_persistence.py` | `tools.browser_camofox_persistence` ❌ |
| `tests/tools/test_browser_cleanup.py` | `tools.browser_cleanup` ❌ |
| `tests/tools/test_browser_cloud_fallback.py` | `tools.browser_cloud_fallback` ❌ |
| `tests/tools/test_browser_cloud_provider_cache.py` | `tools.browser_cloud_provider_cache` ❌ |
| `tests/tools/test_browser_content_none_guard.py` | `tools.browser_content_none_guard` ❌ |
| `tests/tools/test_browser_secret_exfil.py` | `tools.browser_secret_exfil` ❌ |
| `tests/tools/test_browser_ssrf_local.py` | `tools.browser_ssrf_local` ❌ |
| `tests/tools/test_browser_hardening.py` | `tools.browser_hardening` ❌ |
| `tests/tools/test_browser_supervisor.py` | `tools.browser_supervisor` ❌ |
| `tests/tools/test_web_providers.py` | `tools.web_providers` ❌ |
| `tests/tools/test_browser_*.py` (共 22 个文件) | 多个 browser 子模块 ❌ |

### 1.2 Code Execution 代码执行工具集（已删除）
| 测试文件 | 引用死模块 |
|---------|-----------|
| `tests/tools/test_code_execution_modes.py` | `tools.code_execution` ❌ |
| `tests/tools/test_code_execution_windows_env.py` | 已删除的 Windows compat ❌ |
| `tests/tools/test_windows_compat.py` | `tools.windows_compat` ❌ |
| `tests/tools/test_watch_patterns.py` | `tools.watch_patterns` ❌ |
| `tests/tools/test_notify_on_complete.py` | `tools.notify_on_complete` ❌ |
| `tests/tools/test_execute_code_approval_cluster.py` | `tools.execute_code_approval_cluster` ❌ |
| `tests/tools/test_code_execution.py` | `tools.code_execution` ❌ |
| `tests/tools/test_gateway_cwd_contract.py` | 已删除模块 ❌ |
| `tests/tools/test_windows_native_support.py` | `tools.windows_native_support` ❌ |
| `tests/tools/test_zombie_process_cleanup.py` | `tools.zombie_process_cleanup` ❌ |
| `tests/tools/test_voice_cli_integration.py` | `tools.voice_cli_integration` ❌ |
| `tests/tools/test_clipboard.py` | `tools.clipboard` ❌ |

### 1.3 已删除的 Agent 模块对应测试
| 测试文件 | 引用死模块 |
|---------|-----------|
| `tests/agent/test_bedrock_adapter.py` | `agent.bedrock_adapter` ❌ |
| `tests/agent/test_bedrock_1m_context.py` | `agent.bedrock_adapter` ❌ |
| `tests/agent/test_bedrock_integration.py` | `agent.bedrock_adapter` ❌ |
| `tests/agent/test_copilot_acp_client.py` | `agent.copilot_acp_client` ❌ |
| `tests/agent/test_credential_pool.py` | `agent.credential_pool` ❌ |
| `tests/agent/test_curator.py` | `agent.curator` ❌ |
| `tests/agent/test_curator_activity.py` | `agent.curator` ❌ |
| `tests/agent/test_curator_backup.py` | `agent.curator_backup` ❌ |
| `tests/agent/test_curator_classification.py` | `agent.curator` ❌ |
| `tests/agent/test_curator_reports.py` | `agent.curator` ❌ |
| `tests/agent/test_gemini_cloudcode.py` | `agent.gemini_cloudcode_adapter` ❌ |
| `tests/agent/test_gemini_native_adapter.py` | `agent.gemini_native_adapter` ❌ |
| `tests/agent/test_gemini_free_tier_gate.py` | `agent.gemini_*` ❌ |
| `tests/agent/test_gemini_schema.py` | `agent.gemini_schema` ❌ |
| `tests/agent/test_gemini_fast_fallback.py` | `agent.gemini_*` ❌ |
| `tests/agent/test_image_gen_registry.py` | `agent.image_gen_registry` ❌ |
| `tests/agent/test_image_routing.py` | `agent.image_routing` ❌ |
| `tests/agent/test_moonshot_schema.py` | `agent.moonshot_schema` ❌ |
| `tests/agent/test_onboarding.py` | `agent.onboarding` ❌ |
| `tests/agent/test_plugin_llm.py` | `agent.plugin_llm` ❌ |
| `tests/agent/test_transcription_registry.py` | `agent.transcription_registry` ❌ |
| `tests/agent/test_tts_registry.py` | `agent.tts_registry` ❌ |
| `tests/agent/test_video_gen_registry.py` | `agent.video_gen_registry` ❌ |
| `tests/agent/test_azure_identity_adapter.py` | `agent.azure_identity_adapter` ❌ |
| `tests/agent/test_credits_tracker.py` | `agent.credits_tracker` ❌ |
| `tests/agent/test_credits_fixture_snapshot.py` | `agent.credits_tracker` ❌ |
| `tests/agent/test_credits_policy.py` | `agent.credits_tracker` ❌ |
| `tests/agent/test_credits_cold_start.py` | `agent.credits_tracker` ❌ |

### 1.4 已删除的 Gateway 平台模块对应测试
| 测试文件 | 引用死模块 |
|---------|-----------|
| `tests/gateway/test_discord_*.py` (26 个文件) | `gateway.platforms.discord` ❌ |
| `tests/gateway/test_telegram_*.py` (30 个文件) | `gateway.platforms.telegram` ❌ |
| `tests/gateway/test_matrix_*.py` (5 个文件) | `gateway.platforms.matrix` ❌ |
| `tests/gateway/test_matrix.py` | `gateway.platforms.matrix` ❌ |
| `tests/gateway/test_slack_*.py` (4 个文件) | `gateway.platforms.slack` ❌ |
| `tests/gateway/test_whatsapp_*.py` (5 个文件) | `gateway.platforms.whatsapp` ❌ |
| `tests/gateway/test_weixin.py` | `gateway.platforms.weixin` ❌ |
| `tests/gateway/test_msgraph_webhook.py` | `gateway.platforms.msgraph_webhook` ❌ |
| `tests/gateway/test_dingtalk.py` | `gateway.platforms.dingtalk` ❌ |
| `tests/gateway/test_bluebubbles.py` | `gateway.platforms.bluebubbles` ❌ |
| `tests/gateway/test_email.py` | `gateway.platforms.email` ❌ |

### 1.5 已删除的 Plugin 插件系统对应测试
| 测试目录/文件 | 引用死模块 |
|-------------|-----------|
| `tests/honcho_plugin/` (5 个文件) | `plugins.memory.honcho` ❌ |
| `tests/openviking_plugin/` (1 个文件) | `plugins.memory.openviking` ❌ |
| `tests/plugins/dashboard_auth/` (3 个文件) | `plugins.dashboard_auth.*` ❌ |
| `tests/plugins/image_gen/` (2 个文件) | `plugins.image_gen.*` ❌ |
| `tests/plugins/memory/` (4 个文件) | `plugins.memory.*` ❌ |
| `tests/plugins/video_gen/` (3 个文件) | `plugins.video_gen.*` ❌ |
| `tests/plugins/browser/` (1 个文件) | `plugins.browser` ❌ |
| `tests/plugins/test_nemo_relay_plugin.py` | `plugins.nemo_relay` ❌ |
| `tests/plugins/test_retaindb_plugin.py` | `plugins.retaindb` ❌ |
| `tests/plugins/test_teams_pipeline_plugin.py` | `plugins.teams_pipeline` ❌ |

### 1.6 已删除的 CLI 模块对应测试
| 测试文件/目录 | 引用死模块 |
|-------------|-----------|
| `tests/hermes_cli/` (309 个文件, 全部删除) | 引用大量已删除的插件/平台模块 |
| `tests/acp_adapter/` (3 个文件) | `acp_adapter` 整个模块 ❌ |
| `tests/acp/` (13 个文件) | `acp` 模块 ❌ |
| `tests/tui_gateway/` (2 个文件) | `tui_gateway.server` ❌ |
| `tests/website/` (2 个文件) | 已删除的 website 模块 |
| `tests/skills/` (2 个文件) | `youtube_quiz`, `memento_cards` ❌ |

### 1.7 其他死代码测试
| 测试文件 | 引用死模块 |
|---------|-----------|
| `tests/test_batch_runner_checkpoint.py` | `batch_runner` ❌ |
| `tests/test_trajectory_compressor.py` | `trajectory_compressor` ❌ |
| `tests/test_toolset_distributions.py` | `toolset_distributions` ❌ |
| `tests/test_tui_gateway_server.py` | 已删除的 browser/code_exec 引用 |
| `tests/test_yuanbao_*.py` (4 个文件) | `gateway.platforms.yuanbao` ❌ |
| `tests/test_honcho_*.py` (3 个文件) | `plugins.memory.honcho` ❌ |

---

## 2. 修复的测试用例（删除不存在的 API 引用）

### 2.1 test_model_tools.py
- 删除 `TestLegacyToolsetMap.test_expected_legacy_names` — 引用已删除的 `image_tools`、`browser_tools`、`tts_tools` 等遗留工具集
- 修复 `TestBackwardCompat.test_get_all_tool_names_returns_list` — 移除对 `web_search` 工具的断言
- 删除 `TestBackwardCompat.test_get_toolset_for_tool` — `get_toolset_for_tool("web_search")` 返回 `None`

### 2.2 test_toolsets.py
- 修复 `test_hermes_platforms_share_core_tools` — 移除已删除的 `hermes-telegram`、`hermes-discord`、`hermes-whatsapp`、`hermes-slack`、`hermes-signal`、`hermes-homeassistant` 平台
- 删除 `test_hermes_whatsapp_toolset_includes_web_search` — `hermes-whatsapp` 平台已删除

---

## 3. 源代码中发现的死代码

### 3.1 工具集引用死代码（toolsets.py / cli.py）

以下工具集定义了但引用的工具在注册表中不存在（handler 已删除，但工具集定义未清理）：

| 工具集 | 缺失的工具 | 严重程度 |
|--------|-----------|---------|
| `web` | `web_search`, `web_extract` | ⚠️ 完全空工具集 |
| `search` | `web_search` | ⚠️ 完全空工具集 |
| `browser` | `web_search` | ⚠️ 完全空工具集 |
| `image_gen` | `image_generate` | ⚠️ 完全空工具集 |
| `video_gen` | `video_generate` | ⚠️ 完全空工具集 |
| `tts` | `text_to_speech` | ⚠️ 完全空工具集 |
| `moa` | `mixture_of_agents` | ⚠️ 完全空工具集 |
| `hermes-acp` | `web_search`, `web_extract` | ⚠️ 部分缺失 |
| `hermes-webhook` | `web_search`, `web_extract` | ⚠️ 部分缺失 |

### 3.2 run_agent.py 桩函数

| 行号 | 函数 | 状态 |
|------|------|------|
| 1322 | `background_review.get_tasks()` | 📌 返回空列表，注释 `agent.background_review removed` |
| 1331 | `background_review.stop_review()` | 📌 no-op，注释 `agent.background_review removed` |
| 1341 | `background_review.get_state()` | 📌 返回空字典，注释 `agent.background_review removed` |
| 3195 | `_codex_runtime_*()` | 📌 抛出 NotImplementedError，注释 `Codex runtime removed` |
| 2714 | browser daemon 清理逻辑 | 📌 注释 `browser tools removed` |
| 2832 | 消息日志 stub 文本 | 📌 注释 `fabricating stub text` |

### 3.3 model_tools.py 死代码

| 行号 | 说明 |
|------|------|
| 398 | `pass  # code_execution_tool removed` — 工具集解析中的 browser/code_exec 残留 |
| 183 | `# a module-level side effect. It was removed because discover_mcp_tools()` — MCP 发现已移除 |
| 532 | `# The registry still holds their schemas; dispatch just returns a stub error` — 遗留 schema |

### 3.4 toolsets.py 未清理的工具集

以下工具集在 `toolsets.py` 中定义但引用完全死代码：

```
web:        ['web_search', 'web_extract']     → 两个工具都不存在
search:     ['web_search']                     → 工具不存在
browser:    ['web_search']                     → 工具不存在  
image_gen:  ['image_generate']                → 工具不存在
video_gen:  ['video_generate']                → 工具不存在
tts:        ['text_to_speech']                 → 工具不存在
moa:        ['mixture_of_agents']              → 工具不存在
```

### 3.5 完整死模块（0% 覆盖率 + 0 次外部导入）

| 文件 | 行数 | 状态 |
|------|------|------|
| `gateway/stream_dispatch.py` | 41 lines | 💀 **完全死代码** — 无任何外部导入引用 |
| `agent/transports/__init__.py` | 0 lines | 💀 空文件 |
| `gateway/builtin_hooks/__init__.py` | 0 lines | 💀 空文件 |

### 3.6 tools/code_execution_tool.py 部分死代码

- 模块仍然存在且被 auto-discover 加载（`tools/registry.py:60-74`）
- `execute_code` handler 已注册但功能在 `model_tools.py:398` 处被标记为 `pass`
- 测试文件 `test_code_execution_tool.py` 已在清理中删除
- **建议**：评估是否完整删除该模块或修复其功能

### 3.6 test_model_tools.py 遗留死引用

| 删除的测试 | 原因 |
|-----------|------|
| `TestLegacyToolsetMap.test_expected_legacy_names` | 引用了已删除的 `image_tools`, `browser_tools`, `tts_tools` |
| `TestBackwardCompat.test_get_toolset_for_tool` | `web_search` 工具不存在，`get_toolset_for_tool` 返回 `None` |

### 3.7 test_toolsets.py 遗留死引用

| 删除的测试 | 原因 |
|-----------|------|
| `test_hermes_whatsapp_toolset_includes_web_search` | `hermes-whatsapp` 平台已删除 |

---

## 4. 统计数据

| 指标 | 数值 |
|------|------|
| 从 main 拷贝的测试文件总数 | ~1,430 |
| 删除的死代码测试文件数 | ~320 |
| 修复的测试用例数 | 8 |
| 新增测试文件数 | 2 (`test_hermes_time.py`, `test_utils.py`) |
| 新增测试用例数 | 55 |
| 最终可用测试文件数 | ~1,110 |
| 最终收集测试用例数 | 14,166 |
