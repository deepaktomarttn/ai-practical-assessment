import SendIcon from "@mui/icons-material/Send";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import CircularProgress from "@mui/material/CircularProgress";
import Paper from "@mui/material/Paper";
import Stack from "@mui/material/Stack";
import TextField from "@mui/material/TextField";
import Typography from "@mui/material/Typography";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useCallback, useEffect, useRef, useState } from "react";

import {
  fetchAssistantConversation,
  getStoredConversationId,
  listAssistantConversations,
  sendAssistantMessage,
  storeConversationId,
} from "../api/assistant";
import { getErrorMessage } from "../api/errors";
import { ErrorAlert } from "../components/common/ErrorAlert";
import { PageHeader } from "../components/common/PageHeader";

type ChatMessage = { role: "user" | "assistant"; content: string };

export function AssistantPage() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [conversationId, setConversationId] = useState<string | null>(() =>
    getStoredConversationId(),
  );
  const bottomRef = useRef<HTMLDivElement | null>(null);

  const conversationsQuery = useQuery({
    queryKey: ["assistant", "conversations"],
    queryFn: listAssistantConversations,
    staleTime: 60_000,
  });

  useEffect(() => {
    const stored = getStoredConversationId();
    if (!stored) {
      return;
    }
    fetchAssistantConversation(stored)
      .then((detail) => {
        setConversationId(detail.id);
        setMessages(
          detail.messages.map((m) => ({
            role: m.role === "user" ? "user" : "assistant",
            content: m.content,
          })),
        );
      })
      .catch(() => {
        storeConversationId(null);
      });
  }, []);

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
      void conversationsQuery.refetch();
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

  const startNewChat = () => {
    setConversationId(null);
    storeConversationId(null);
    setMessages([]);
    setInput("");
  };

  const errorMessage = chatMutation.error
    ? getErrorMessage(chatMutation.error)
    : null;

  return (
    <Box>
      <PageHeader
        title="AI Support Assistant"
        subtitle="Ask about policies (RAG) or your tickets (authorized tools)."
        actions={
          <Button variant="outlined" size="small" onClick={startNewChat}>
            New chat
          </Button>
        }
      />

      {errorMessage ? (
        <Box sx={{ mb: 2 }}>
          <ErrorAlert message={errorMessage} />
        </Box>
      ) : null}

      <Paper
        variant="outlined"
        sx={{
          display: "flex",
          flexDirection: "column",
          minHeight: { xs: 420, md: 520 },
          maxHeight: { xs: "70vh", md: "72vh" },
        }}
      >
        <Box sx={{ flex: 1, overflow: "auto", p: 2 }}>
          {messages.length === 0 ? (
            <Typography color="text.secondary" sx={{ maxWidth: 560 }}>
              Try: &quot;What is your ticket resolution or SLA policy?&quot; or
              &quot;What is the status of ticket #1?&quot;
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
                    borderRadius: 2,
                    bgcolor:
                      msg.role === "user" ? "primary.main" : "grey.100",
                    color: msg.role === "user" ? "primary.contrastText" : "text.primary",
                    whiteSpace: "pre-wrap",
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
    </Box>
  );
}