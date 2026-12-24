import { alpha } from "@mui/material/styles";

import { brand } from "./brand";

/** Subtle tech grid over the main canvas (fixed, non-interactive). */
export const canvasGrid = `linear-gradient(${alpha(brand.neonCyan, 0.07)} 1px, transparent 1px),
  linear-gradient(90deg, ${alpha(brand.neonCyan, 0.07)} 1px, transparent 1px)`;

export const canvasGridSize = "48px 48px";

/** Glass panel used on cards and chat surfaces. */
export function glassPanel(borderAccent: string = brand.neonCyan) {
  return {
    backgroundColor: alpha(brand.panel, 0.82),
    backdropFilter: "blur(14px)",
    WebkitBackdropFilter: "blur(14px)",
    border: `1px solid ${alpha(borderAccent, 0.22)}`,
    boxShadow: `0 0 0 1px ${alpha("#fff", 0.04)} inset, 0 8px 32px ${alpha(
      brand.midnight,
      0.45,
    )}`,
  };
}

export function neonGlow(color: string, intensity = 0.45) {
  return `0 0 20px ${alpha(color, intensity)}, 0 0 40px ${alpha(color, intensity * 0.35)}`;
}
