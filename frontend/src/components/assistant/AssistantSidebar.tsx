import AddIcon from "@mui/icons-material/Add";
import Box from "@mui/material/Box";
import Button from "@mui/material/Button";
import Chip from "@mui/material/Chip";
import List from "@mui/material/List";
import ListItemButton from "@mui/material/ListItemButton";
import ListItemText from "@mui/material/ListItemText";
import Paper from "@mui/material/Paper";
import Skeleton from "@mui/material/Skeleton";
import Typography from "@mui/material/Typography";
import type { SxProps, Theme } from "@mui/material/styles";

import type { AssistantConversationSummary } from "../../api/assistant";

function formatRelativeTime(iso: string | undefined): string {
  if (!iso) {
    return "";
  }
  const date = new Date(iso);
  const diffMins = Math.floor((Date.now() - date.getTime()) / 60_000);
  if (diffMins < 1) {
    return "Just now";
  }
  if (diffMins < 60) {
    return `${diffMins}m ago`;
  }
  const diffHours = Math.floor(diffMins / 60);
  if (diffHours < 24) {
    return `${diffHours}h ago`;
  }
  return date.toLocaleDateString();
}

export type AssistantSidebarProps = {
  conversations: AssistantConversationSummary[];
  activeId: string | null;
  loading: boolean;
  onNewChat: () => void;
  onSelect: (id: string) => void;
  sx?: SxProps<Theme>;
};

export function AssistantSidebar({
  conversations,
  activeId,
  loading,
  onNewChat,
  onSelect,
  sx,
}: AssistantSidebarProps) {
  return (
    <Paper
      variant="outlined"
      sx={{
        display: "flex",
        flexDirection: "column",
        minHeight: { xs: 200, md: 520 },
        maxHeight: { xs: 240, md: "72vh" },
        width: { xs: "100%", md: 280 },
        flexShrink: 0,
        ...sx,
      }}
    >
      <Box
        sx={{
          p: 1.5,
          borderBottom: 1,
          borderColor: "divider",
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: 1,
        }}
      >
        <Typography variant="subtitle1" fontWeight={600}>
          Chats
        </Typography>
        <Button
          size="small"
          variant="contained"
          startIcon={<AddIcon />}
          onClick={onNewChat}
        >
          New chat
        </Button>
      </Box>

      <List
        dense
        sx={{
          flex: 1,
          overflow: "auto",
          py: 0.5,
          px: 0.5,
        }}
      >
        {loading
          ? Array.from({ length: 4 }).map((_, i) => (
              <Skeleton key={i} height={52} sx={{ mx: 1, my: 0.5 }} />
            ))
          : null}
        {!loading && conversations.length === 0 ? (
          <Typography variant="body2" color="text.secondary" sx={{ px: 2, py: 2 }}>
            No chats yet. Start a new conversation.
          </Typography>
        ) : null}
        {conversations.map((item) => {
          const selected = item.id === activeId;
          return (
            <ListItemButton
              key={item.id}
              selected={selected}
              onClick={() => onSelect(item.id)}
              sx={{
                borderRadius: 1,
                mb: 0.25,
                alignItems: "flex-start",
                flexDirection: "column",
              }}
            >
              <ListItemText
                primary={item.title}
                secondary={formatRelativeTime(item.updated_at)}
                primaryTypographyProps={{
                  noWrap: true,
                  fontWeight: selected ? 600 : 400,
                  fontSize: "0.875rem",
                }}
                secondaryTypographyProps={{ fontSize: "0.75rem" }}
                sx={{ m: 0, width: "100%" }}
              />
              {item.pending_confirmation ? (
                <Chip
                  label="Awaiting reply"
                  size="small"
                  color="warning"
                  sx={{ mt: 0.5 }}
                />
              ) : null}
            </ListItemButton>
          );
        })}
      </List>
    </Paper>
  );
}
