/**
 * ChatPage — lightweight chat UI with SSE streaming.
 *
 * Replaces the xterm.js + PTY + tui_gateway stack with a simple HTTP API
 * that streams agent responses as SSE deltas. The interaction model mirrors
 * `uv run hermes` CLI: type a message, see the agent respond with streaming
 * text and tool calls.
 */

import { Button } from "@nous-research/ui/ui/components/button";
import { Typography } from "@nous-research/ui/ui/components/typography/index";
import { sendChatMessage } from "@/lib/api";
import { cn } from "@/lib/utils";
import { Markdown } from "@/components/Markdown";
import { ToolCall, type ToolEntry } from "@/components/ToolCall";
import { Send, Loader2 } from "lucide-react";
import {
  useCallback,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";

import { ChatSidebar } from "@/components/ChatSidebar";
import { usePageHeader } from "@/contexts/usePageHeader";
import { useI18n } from "@/i18n";
import { PluginSlot } from "@/plugins";
import { useTheme } from "@/themes";

// Channel id ties this chat tab to its sidebar. Generated once per mount.
function generateChannelId(): string {
  if (typeof crypto !== "undefined" && "randomUUID" in crypto) {
    return crypto.randomUUID();
  }
  return `chat-${Math.random().toString(36).slice(2)}-${Date.now().toString(36)}`;
}

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  toolCalls: ToolEntry[];
  streaming?: boolean;
  timestamp: number;
}

export default function ChatPage({ isActive = true }: { isActive?: boolean }) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [streaming, setStreaming] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);
  const inputRef = useRef<HTMLTextAreaElement | null>(null);
  const abortRef = useRef<AbortController | null>(null);
  const { setEnd } = usePageHeader();
  const { t } = useI18n();
  const { theme } = useTheme();
  const [narrow, setNarrow] = useState(() =>
    typeof window !== "undefined"
      ? window.matchMedia("(max-width: 1023px)").matches
      : false,
  );

  const channel = useMemo(() => generateChannelId(), []);
  const modelToolsLabel = useMemo(
    () => `${t.app.modelToolsSheetTitle} ${t.app.modelToolsSheetSubtitle}`,
    [t.app.modelToolsSheetSubtitle, t.app.modelToolsSheetTitle],
  );

  useEffect(() => {
    const mql = window.matchMedia("(max-width: 1023px)");
    const sync = () => setNarrow(mql.matches);
    sync();
    mql.addEventListener("change", sync);
    return () => mql.removeEventListener("change", sync);
  }, []);

  useEffect(() => {
    if (!isActive) {
      setEnd(null);
      return;
    }
    if (!narrow) {
      setEnd(null);
      return;
    }
    setEnd(
      <Button
        ghost
        className={cn(
          "shrink-0 rounded border border-current/20",
          "px-2 py-1 text-xs font-medium tracking-wide",
          "text-text-secondary hover:text-midground hover:bg-midground/5",
        )}
      >
        <span className="inline-flex items-center gap-1.5">
          {modelToolsLabel}
        </span>
      </Button>,
    );
    return () => setEnd(null);
  }, [isActive, narrow, modelToolsLabel, setEnd]);

  // Auto-scroll to bottom
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  // Focus input when tab becomes active
  useEffect(() => {
    if (isActive) {
      inputRef.current?.focus();
    }
  }, [isActive]);

  const handleSend = useCallback(async () => {
    const text = input.trim();
    if (!text || streaming) return;

    const userMsg: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: text,
      toolCalls: [],
      timestamp: Date.now(),
    };

    const assistantMsg: ChatMessage = {
      id: crypto.randomUUID(),
      role: "assistant",
      content: "",
      toolCalls: [],
      streaming: true,
      timestamp: Date.now(),
    };

    setMessages((prev) => [...prev, userMsg, assistantMsg]);
    setInput("");
    setStreaming(true);

    const controller = new AbortController();
    abortRef.current = controller;

    try {
      const stream = sendChatMessage({
        message: text,
        session_id: "dashboard-chat",
      });

      for await (const event of stream) {
        if (controller.signal.aborted) break;

        switch (event.type) {
          case "delta":
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMsg.id
                  ? { ...m, content: m.content + event.content }
                  : m,
              ),
            );
            break;
          case "tool_call":
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMsg.id
                  ? {
                      ...m,
                      toolCalls: [
                        ...m.toolCalls,
                        {
                          kind: "tool" as const,
                          id: crypto.randomUUID(),
                          tool_id: crypto.randomUUID(),
                          name: event.name,
                          context: JSON.stringify(event.args),
                          status: "running" as const,
                          startedAt: Date.now(),
                        },
                      ],
                    }
                  : m,
              ),
            );
            break;
          case "tool_result":
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMsg.id
                  ? {
                      ...m,
                      toolCalls: m.toolCalls.map((tc) =>
                        tc.name === event.name && tc.status === "running"
                          ? {
                              ...tc,
                              status: "done" as const,
                              summary: event.summary,
                              completedAt: Date.now(),
                            }
                          : tc,
                      ),
                    }
                  : m,
              ),
            );
            break;
          case "error":
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMsg.id
                  ? {
                      ...m,
                      content: m.content + `\n\n**Error:** ${event.message}`,
                      streaming: false,
                    }
                  : m,
              ),
            );
            break;
          case "done":
            setMessages((prev) =>
              prev.map((m) =>
                m.id === assistantMsg.id ? { ...m, streaming: false } : m,
              ),
            );
            break;
        }
      }
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : String(err);
      setMessages((prev) =>
        prev.map((m) =>
          m.id === assistantMsg.id
            ? {
                ...m,
                content: m.content + `\n\n**Error:** ${msg}`,
                streaming: false,
              }
            : m,
        ),
      );
    } finally {
      setStreaming(false);
      abortRef.current = null;
    }
  }, [input, streaming]);

  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
      if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        handleSend();
      }
    },
    [handleSend],
  );

  const terminalBg = theme.terminalBackground ?? "#0d1a1a";

  return (
    <div className="flex min-h-0 flex-1 flex-col gap-2">
      <PluginSlot name="chat:top" />

      <div className="flex min-h-0 flex-1 flex-col gap-2 lg:flex-row lg:gap-3">
        {/* Chat area */}
        <div
          className={cn(
            "relative flex min-h-0 min-w-0 flex-1 flex-col overflow-hidden rounded-lg",
          )}
          style={{
            backgroundColor: terminalBg,
            boxShadow: "0 8px 32px rgba(0, 0, 0, 0.4)",
          }}
        >
          {/* Messages */}
          <div className="min-h-0 flex-1 overflow-y-auto px-4 py-4 space-y-4">
            {messages.length === 0 && (
              <div className="flex items-center justify-center h-full">
                <Typography
                  mondwest
                  className="text-display text-[1.125rem] leading-[0.95] tracking-[0.0525rem] text-text-tertiary"
                  style={{ mixBlendMode: "plus-lighter" }}
                >
                  {t.app.nav.chat}
                </Typography>
              </div>
            )}

            {messages.map((msg) => (
              <div
                key={msg.id}
                className={cn(
                  "flex gap-3",
                  msg.role === "user" ? "justify-end" : "justify-start",
                )}
              >
                <div
                  className={cn(
                    "max-w-[85%] min-w-0 rounded-lg px-4 py-3",
                    msg.role === "user"
                      ? "bg-primary/15 text-foreground border border-primary/20"
                      : "bg-muted/30 text-foreground border border-border/40",
                  )}
                >
                  {/* Tool calls */}
                  {msg.toolCalls.length > 0 && (
                    <div className="space-y-1.5 mb-2">
                      {msg.toolCalls.map((tc) => (
                        <ToolCall key={tc.id} tool={tc} />
                      ))}
                    </div>
                  )}

                  {/* Content */}
                  {msg.content && (
                    <Markdown
                      content={msg.content}
                      streaming={msg.streaming}
                    />
                  )}

                  {/* Streaming indicator when no content yet */}
                  {msg.streaming && !msg.content && msg.toolCalls.length === 0 && (
                    <div className="flex items-center gap-2 text-text-tertiary text-sm">
                      <Loader2 className="h-3.5 w-3.5 animate-spin" />
                      <span>Thinking...</span>
                    </div>
                  )}
                </div>
              </div>
            ))}

            <div ref={messagesEndRef} />
          </div>

          {/* Input area */}
          <div className="shrink-0 border-t border-border/40 px-4 py-3">
            <div className="flex gap-2">
              <textarea
                ref={inputRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Type a message... (Enter to send, Shift+Enter for newline)"
                disabled={streaming}
                rows={1}
                className={cn(
                  "flex-1 resize-none rounded-md border border-border/60",
                  "bg-muted/20 px-3 py-2 text-sm text-foreground",
                  "placeholder:text-text-tertiary",
                  "focus:outline-none focus:border-primary/50 focus:ring-1 focus:ring-primary/30",
                  "disabled:opacity-50",
                )}
                style={{ maxHeight: "120px" }}
                onInput={(e) => {
                  const el = e.currentTarget;
                  el.style.height = "auto";
                  el.style.height = Math.min(el.scrollHeight, 120) + "px";
                }}
              />
              <Button
                onClick={handleSend}
                disabled={!input.trim() || streaming}
                className="shrink-0 self-end"
              >
                {streaming ? (
                  <Loader2 className="h-4 w-4 animate-spin" />
                ) : (
                  <Send className="h-4 w-4" />
                )}
              </Button>
            </div>
          </div>
        </div>

        {/* Sidebar */}
        {!narrow && (
          <div
            id="chat-side-panel"
            role="complementary"
            aria-label={modelToolsLabel}
            className="flex min-h-0 shrink-0 flex-col overflow-hidden lg:h-full lg:w-80"
          >
            <div className="min-h-0 flex-1 overflow-hidden">
              <ChatSidebar channel={channel} />
            </div>
          </div>
        )}
      </div>

      <PluginSlot name="chat:bottom" />
    </div>
  );
}

declare global {
  interface Window {
    __HERMES_SESSION_TOKEN__?: string;
    __HERMES_AUTH_REQUIRED__?: boolean;
  }
}
