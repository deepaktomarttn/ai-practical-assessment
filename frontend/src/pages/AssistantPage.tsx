import HistoryIcon from "@mui/icons-material/History";
import SendIcon from "@mui/icons-material/Send";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import CircularProgress from "@mui/material/CircularProgress";
import Drawer from "@mui/material/Drawer";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useCallback, useEffect, useRef, useState } from "react";

import {
  type AssistantConversationSummary,
  fetchAssistantConversation,
  getStoredConversationId,
  listAssistantConversations,
  sendAssistantMessage,
  storeConversationId,
} from "../api/assistant";
import { getErrorMessage } from "../api/errors";
import { AssistantSidebar } from "../components/assistant/AssistantSidebar";
import { ErrorAlert } from "../components/common/ErrorAlert";
import { alpha } from "@mui/material/styles";

import { brand } from "../theme/brand";
import { PageHeader } from "../components/common/PageHeader";

type ChatMessage = { role: "user" | "assistant"; content: string };

const CONVERSATIONS_KEY = ["assistant", "conversations"] as const;

function titleFromFirstMessage(text: string): string {
  const cleaned = text.trim().replace(/\s+/g, " ");
  if (cleaned.length <= 56) {
    return cleaned || "New chat";
  }
  return `${cleaned.slice(0, 53)}…`;
}

export function AssistantPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [conversationId, setConversationId] = useState<string | null>(() =>
    getStoredConversationId(),
  );
  const [historyOpen, setHistoryOpen] = useState(false);
  const bottomRef = useRef<HTMLDivElement | null>(null);
  const queryClient = useQueryClient();

  const conversationsQuery = useQuery({
    queryKey: CONVERSATIONS_KEY,
    queryFn: listAssistantConversations,
    staleTime: 60_000,
  });

  const loadConversation = useCallback(async (id: string) => {
    const detail = await fetchAssistantConversation(id);
    setConversationId(detail.id);
    storeConversationId(detail.id);
    setMessages(
      detail.messages.map((m) => ({
        role: m.role === "user" ? "user" : "assistant",
        content: m.content,
      })),
    );
    setHistoryOpen(false);
  }, []);

  useEffect(() => {
    const stored = getStoredConversationId();
    if (!stored) {
      return;
    }
    loadConversation(stored).catch(() => {
      storeConversationId(null);
      setConversationId(null);
    });
  }, [loadConversation]);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const chatMutation = useMutation({
    mutationFn: (text: string) => sendAssistantMessage(text, conversationId),
    onSuccess: (data, text) => {
      setConversationId(data.conversation_id);
      storeConversationId(data.conversation_id);
      setMessages((prev) => [
        ...prev,
        { role: "user", content: text },
        { role: "assistant", content: data.reply },
      ]);
      setInput("");

      queryClient.setQueryData<AssistantConversationSummary[]>(
        CONVERSATIONS_KEY,
        (prev) => {
          const list = prev ?? [];
          const prior = list.find((c) => c.id === data.conversation_id);
          const entry: AssistantConversationSummary = {
            id: data.conversation_id,
            title:
              prior?.title && prior.title !== "New chat"
                ? prior.title
                : titleFromFirstMessage(text),
            updated_at: new Date().toISOString(),
            message_count: (prior?.message_count ?? 0) + 2,
            pending_confirmation: data.pending_confirmation,
          };
          return [entry, ...list.filter((c) => c.id !== data.conversation_id)];
        },
      );
    },
  });

  const onSubmit = useCallback(
    (event: React.FormEvent) => {
      event.preventDefault();
      const trimmed = input.trim();
      if (!trimmed || chatMutation.isPending) {
        return;
      }
      chatMutation.mutate(trimmed);
    },
    [chatMutation, input],
  );

  const startNewChat = useCallback(() => {
    setConversationId(null);
    storeConversationId(null);
    setMessages([]);
    setInput("");
    setHistoryOpen(false);
  }, []);

  const sidebarProps = {
    conversations: conversationsQuery.data ?? [],
    activeId: conversationId,
    loading: conversationsQuery.isLoading,
    onNewChat: startNewChat,
    onSelect: (id: string) => {
      void loadConversation(id);
    },
  };

  const errorMessage = chatMutation.error ? getErrorMessage(chatMutation.error) : null;

  const chatPane = (
    <Paper
      variant="outlined"
      sx={{
        display: "flex",
        flexDirection: "column",
        flex: 1,
        minWidth: 0,
        minHeight: { xs: 420, md: 520 },
        maxHeight: { xs: "70vh", md: "72vh" },
      }}
    >
      <Box sx={{ flex: 1, overflow: "auto", p: 2 }}>
        {messages.length === 0 ? (
          <Typography color="text.secondary" sx={{ maxWidth: 560 }}>
            Try: &quot;What is your ticket resolution or SLA policy?&quot; or &quot;What
            is the status of ticket #6?&quot;
          </Typography>
        ) : (
          <Stack spacing={2}>
            {messages.map((msg, index) => (
              <Box
                key={`${msg.role}-${index}`}
                sx={{
                  alignSelf: msg.role === "user" ? "flex-end" : "flex-start",
                  maxWidth: "85%",
                  px: 2,
                  py: 1.25,
                  borderRadius: 2.5,
                  whiteSpace: "pre-wrap",
                  ...(msg.role === "user"
                    ? {
                        background: `linear-gradient(135deg, ${brand.neonCyan} 0%, ${brand.teal} 100%)`,
                        color: brand.void,
                        fontWeight: 500,
                        boxShadow: `0 0 20px ${alpha(brand.neonCyan, 0.35)}`,
                      }
                    : {
                        bgcolor: alpha(brand.panel, 0.9),
                        color: "text.primary",
                        border: `1px solid ${alpha(brand.neonViolet, 0.25)}`,
                        boxShadow: `0 0 16px ${alpha(brand.neonViolet, 0.12)}, inset 0 1px 0 ${alpha(
                          "#fff",
                          0.06,
                        )}`,
                      }),
                }}
              >
                {msg.content}
              </Box>
            ))}
            <div ref={bottomRef} />
          </Stack>
        )}
      </Box>

      <Box
        component="form"
        onSubmit={onSubmit}
        sx={{
          p: 2,
          borderTop: 1,
          borderColor: "divider",
          display: "flex",
          gap: 1,
        }}
      >
        <TextField
          fullWidth
          size="small"
          placeholder="Type your message…"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          disabled={chatMutation.isPending}
          multiline
          maxRows={4}
        />
        <Button
          type="submit"
          variant="contained"
          disabled={chatMutation.isPending || !input.trim()}
          endIcon={
            chatMutation.isPending ? (
              <CircularProgress size={18} color="inherit" />
            ) : (
              <SendIcon />
            )
          }
        >
          Send
        </Button>
      </Box>
    </Paper>
  );

  return (
    <Box>
      <PageHeader
        title="AI Support Assistant"
        subtitle="Policies via RAG · live tickets via authorized tools."
        actions={
          <Button
            variant="outlined"
            size="small"
            startIcon={<HistoryIcon />}
            sx={{ display: { md: "none" } }}
            onClick={() => setHistoryOpen(true)}
          >
            History
          </Button>
        }
      />

      {errorMessage ? (
        <Box sx={{ mb: 2 }}>
          <ErrorAlert message={errorMessage} />
        </Box>
      ) : null}

      <Box
        sx={{
          display: "flex",
          gap: 2,
          flexDirection: { xs: "column", md: "row" },
          alignItems: "stretch",
        }}
      >
        <AssistantSidebar
          {...sidebarProps}
          sx={{ display: { xs: "none", md: "flex" } }}
        />
        {chatPane}
      </Box>

      <Drawer
        anchor="left"
        open={historyOpen}
        onClose={() => setHistoryOpen(false)}
        sx={{ display: { md: "none" } }}
        PaperProps={{ sx: { width: 300, p: 1 } }}
      >
        <AssistantSidebar
          {...sidebarProps}
          sx={{ border: "none", maxHeight: "100%" }}
        />
      </Drawer>
    </Box>
  );
}
