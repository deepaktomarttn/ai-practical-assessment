import { apiClient } from "./client";

export type AssistantChatResponse = {
  conversation_id: string;
  reply: string;
  tools_used: string[];
  retrieval_sources: string[];
  pending_confirmation: boolean;
};

export type AssistantConversationSummary = {
  id: string;
  title: string;
  updated_at: string;
  message_count: number;
  pending_confirmation: boolean;
};

export type AssistantMessageItem = {
  id: number;
  role: string;
  content: string;
  created_at: string;
};

export type AssistantConversationDetail = {
  id: string;
  title: string;
  messages: AssistantMessageItem[];
  pending_confirmation: boolean;
};

const STORAGE_KEY = "assistant_active_conversation_id";

export function getStoredConversationId(): string | null {
  return sessionStorage.getItem(STORAGE_KEY);
}

export function storeConversationId(id: string | null): void {
  if (id) {
    sessionStorage.setItem(STORAGE_KEY, id);
  } else {
    sessionStorage.removeItem(STORAGE_KEY);
  }
}

export async function sendAssistantMessage(
  message: string,
  conversationId?: string | null,
): Promise<AssistantChatResponse> {
  const { data } = await apiClient.post<AssistantChatResponse>("/assistant/chat", {
    message,
    conversation_id: conversationId ?? undefined,
  });
  return data;
}

export async function listAssistantConversations(): Promise<
  AssistantConversationSummary[]
> {
  const { data } = await apiClient.get<AssistantConversationSummary[]>(
    "/assistant/conversations",
  );
  return data;
}

export async function fetchAssistantConversation(
  id: string,
): Promise<AssistantConversationDetail> {
  const { data } = await apiClient.get<AssistantConversationDetail>(
    `/assistant/conversations/${id}`,
  );
  return data;
}
