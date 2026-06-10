# Plan: Dashboard API 对话页面

## Context

当前 Chat 标签页使用 xterm.js + PTY + tui_gateway + ui-tui（Node.js 前端）的终端模拟方案，太重且依赖已删除模块。需要替换为基于 HTTP API + SSE 流式的轻量对话页面，还原 `uv run hermes` CLI 的对话体验。

## 方案

### 后端：新增 `POST /api/chat` 端点

在 `web_server.py` 中添加 SSE 流式聊天端点：

- 接收 `{"message": "用户输入", "model": "...", "session_id": "..."}`
- 创建/复用 `AIAgent` 实例（每个 session 一个）
- 调用 `agent.process_message()` → 内部走 `run_conversation()` 循环
- 通过 SSE 流式返回：`data: {"type": "delta", "content": "..."} ` → `data: {"type": "done"}` 
- 工具调用也作为事件推送：`data: {"type": "tool_call", "name": "...", "args": {...}}`

### 前端：重写 ChatPage.tsx

替换 xterm.js 终端方案为简单聊天界面：

- 输入框 + 发送按钮
- 消息列表（用户/助手气泡），Markdown 渲染
- 工具调用展示（折叠卡片）
- SSE 流式接收，助手消息实时打字效果
- 复用现有的 `Markdown` 组件和 `ToolCall` 组件

### 涉及文件

| 文件 | 操作 | 说明 |
|------|------|------|
| `hermes_cli/web_server.py` | 新增 `POST /api/chat` + SSE | 后端聊天端点 |
| `web/src/pages/ChatPage.tsx` | 重写 | 移除 xterm.js，改为简单聊天 UI |
| `web/src/lib/api.ts` | 新增 `sendChatMessage()` | 前端 SSE 调用封装 |

### 不涉及

- 无需恢复 `tui_gateway/`、`ui-tui/`、`_make_tui_argv`
- 无需安装 Node.js 或 npm
- 无需修改 `gateway/`、`main.py`

## 实施

### 步骤 1：后端 SSE 聊天端点

**文件**: `hermes_cli/web_server.py`

新增两个端点：

```python
@app.post("/api/chat")
async def chat_completion(request: Request):
    """Send a message to the agent, return SSE stream."""
    body = await request.json()
    message = body.get("message", "")
    model = body.get("model")
    session_id = body.get("session_id", "default")
    
    return StreamingResponse(
        _chat_stream(message, model, session_id),
        media_type="text/event-stream",
    )


async def _chat_stream(message: str, model: str | None, session_id: str):
    """SSE generator: runs agent conversation, yields deltas."""
    from run_agent import AIAgent
    
    agent = _get_or_create_agent(session_id, model)
    
    yield f"data: {json.dumps({'type': 'start'})}\n\n"
    
    try:
        # Run the conversation, collecting output
        response = agent.process_message(message)
        # Stream the response back
        for chunk in _split_into_chunks(response):
            yield f"data: {json.dumps({'type': 'delta', 'content': chunk})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'type': 'error', 'message': str(e)})}\n\n"
    
    yield f"data: {json.dumps({'type': 'done'})}\n\n"
```

### 步骤 2：前端 ChatPage.tsx 重写

**文件**: `web/src/pages/ChatPage.tsx`

当前现状：~250 行 xterm.js + WebSocket + PTY 逻辑

改为：简单的 React 聊天组件

```tsx
function ChatPage({ isActive }) {
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState("")
  const [streaming, setStreaming] = useState(false)
  
  const send = async () => {
    // POST /api/chat, read SSE stream
    // Update messages in real-time
  }
  
  return (
    <div className="chat-container">
      <div className="messages">
        {messages.map(m => <MessageBubble key={m.id} {...m} />)}
      </div>
      <div className="input-area">
        <textarea value={input} onChange={...} />
        <button onClick={send}>Send</button>
      </div>
    </div>
  )
}
```

### 步骤 3：api.ts 新增函数

**文件**: `web/src/lib/api.ts`

```ts
export async function* sendChatMessage(body: ChatRequest): AsyncGenerator<ChatEvent> {
  const resp = await fetch(`${HERMES_BASE_PATH}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json", ...authHeader() },
    body: JSON.stringify(body),
  })
  const reader = resp.body.getReader()
  // Parse SSE stream, yield events
}
```

## 验证

1. 启动 `uv run hermes dashboard`
2. 打开 Chat 页面，不再出现 WebSocket 错误
3. 发送消息，收到流式回复
4. Markdown 渲染正常，工具调用展示正常

## 风险

| 风险 | 程度 | 缓解 |
|------|------|------|
| Agent 初始化复杂，多参数依赖 | 中 | 复用 HermesCLI 中的 AIAgent 初始化逻辑 |
| SSE 流式传输在反向代理下被缓冲 | 低 | 设置 X-Accel-Buffering: no 头 |
| 并发多 session 时 agent 状态管理 | 低 | 先用字典按 session_id 缓存 agent 实例 |

## 不涉及的范围

- 会话持久化（后续可加）
- 工具调用实时流式展示（首版展示结果即可）
- 多会话切换（首版单一会话）
