import type { TicketStatus } from "../types";
import { brand } from "../theme/brand";

/** Solid accent + filled gradient for status UI (counts + badges). */
export const STATUS_STYLE: Record<
  TicketStatus,
  { accent: string; gradient: string; text: string }
> = {
  Open: {
    accent: "#0ea5e9",
    gradient: "linear-gradient(135deg, #7dd3fc 0%, #0ea5e9 50%, #0369a1 100%)",
    text: "#ffffff",
  },
  "In Progress": {
    accent: "#f97316",
    gradient: "linear-gradient(135deg, #fdba74 0%, #f97316 50%, #c2410c 100%)",
    text: "#ffffff",
  },
  Resolved: {
    accent: brand.tealDark,
    gradient: `linear-gradient(135deg, #5eead4 0%, ${brand.teal} 50%, ${brand.tealDark} 100%)`,
    text: "#ffffff",
  },
  Closed: {
    accent: "#78716c",
    gradient: "linear-gradient(135deg, #d6d3d1 0%, #78716c 50%, #44403c 100%)",
    text: "#ffffff",
  },
  Cancelled: {
    accent: brand.roseDark,
    gradient: `linear-gradient(135deg, ${brand.coral} 0%, ${brand.rose} 50%, ${brand.roseDark} 100%)`,
    text: "#ffffff",
  },
};

/** Gradient for the aggregate "All" count box (aligned with app theme). */
export const ALL_COUNT_STYLE = {
  accent: brand.neonViolet,
  gradient: `linear-gradient(135deg, ${brand.neonCyan} 0%, ${brand.neonViolet} 50%, ${brand.roseDark} 100%)`,
  text: "#ffffff",
} as const;
