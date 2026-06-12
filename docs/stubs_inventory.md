# 清理过程中产生的桩函数/死引用清单

> 生成日期：2026-06-12
> 分支：clean-harness-fix

---

## 已清理（本轮）

| 行号 | 文件 | 内容 | 处理方式 |
|------|------|------|---------|
| L3614 | `run_agent.py` | `_lookup_supports_vision = lambda m: None` | ❌ 删除 — 死 lambda，真实函数在 vision_routing.py |
| L4333 | `run_agent.py` | `_run_codex_app_server_turn()` — NotImplementedError | ❌ 删除函数 + `conversation_loop.py` 调用方 |
| ~L730 | `conversation_loop.py` | `if agent.api_mode == "codex_app_server":` 调用块 | ❌ 删除 — api_mode 不可达 |
| L2687 | `run_agent.py` | `# Clean browser daemon sessions (browser tools removed)` | ❌ 删除孤立注释 |
| L3898 | `run_agent.py` | `# dead providers removed` | ❌ 删除孤立注释 |
| L397-427 | `model_tools.py` | `pass # code_execution_tool removed` + discord 动态 schema | ❌ 删除 — 代码路径不可达 |
| L219 | `toolsets.py` | `# honcho toolset removed` | ❌ 删除孤立注释 |

## 保留（有外部调用方）

| 行号 | 文件 | 函数 | 当前行为 |
|------|------|------|---------|
| L3168 | `run_agent.py` | `_run_codex_stream()` | `NotImplementedError("Codex responses API is not available")` |
| L3171 | `run_agent.py` | `_try_refresh_codex_client_credentials()` | `return False` |
| L3174 | `run_agent.py` | `_try_refresh_nous_client_credentials()` | `return False` |

## 总计

| 状态 | 数量 |
|------|------|
| 本轮已清理 | 7 处 |
| 保留桩函数 | 3 处（有外部调用方） |
