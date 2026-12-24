import { alpha, createTheme } from "@mui/material/styles";

import { brand } from "./brand";
import { canvasGrid, canvasGridSize, glassPanel, neonGlow } from "./surfaces";

const headlineFont = '"Space Grotesk", "Outfit", sans-serif';

export const theme = createTheme({
  palette: {
    mode: "dark",
    primary: {
      main: brand.neonCyan,
      dark: "#0891b2",
      light: "#67e8f9",
      contrastText: brand.void,
    },
    secondary: {
      main: brand.neonViolet,
      dark: "#7c3aed",
      light: "#c4b5fd",
      contrastText: "#ffffff",
    },
    success: {
      main: "#34d399",
    },
    warning: {
      main: "#fbbf24",
    },
    error: {
      main: "#f87171",
    },
    text: {
      primary: "#e2e8f0",
      secondary: "#94a3b8",
    },
    divider: alpha(brand.neonCyan, 0.12),
    background: {
      default: brand.void,
      paper: alpha(brand.panel, 0.92),
    },
  },
  typography: {
    fontFamily: '"Outfit", "Helvetica", "Arial", sans-serif',
    h4: {
      fontFamily: headlineFont,
      fontWeight: 700,
      letterSpacing: "-0.03em",
    },
    h5: {
      fontFamily: headlineFont,
      fontWeight: 700,
      letterSpacing: "-0.02em",
    },
    h6: {
      fontFamily: headlineFont,
      fontWeight: 600,
    },
    subtitle1: {
      fontFamily: headlineFont,
    },
    button: {
      textTransform: "none",
      fontWeight: 600,
      letterSpacing: "0.02em",
    },
  },
  shape: {
    borderRadius: 16,
  },
  components: {
    MuiCssBaseline: {
      styleOverrides: {
        "@keyframes auroraPulse": {
          "0%, 100%": { opacity: 0.55 },
          "50%": { opacity: 0.9 },
        },
        body: {
          backgroundColor: brand.void,
          backgroundImage: `radial-gradient(ellipse 80% 50% at 50% -20%, ${alpha(
            brand.neonViolet,
            0.22,
          )}, transparent 50%),
            radial-gradient(ellipse 60% 40% at 100% 50%, ${alpha(
              brand.roseDark,
              0.15,
            )}, transparent 45%),
            radial-gradient(ellipse 50% 30% at 0% 80%, ${alpha(
              brand.teal,
              0.12,
            )}, transparent 40%)`,
          backgroundAttachment: "fixed",
          "&::before": {
            content: '""',
            position: "fixed",
            inset: 0,
            pointerEvents: "none",
            zIndex: -1,
            backgroundImage: canvasGrid,
            backgroundSize: canvasGridSize,
            maskImage:
              "radial-gradient(ellipse 85% 75% at 50% 40%, black 20%, transparent 70%)",
            WebkitMaskImage:
              "radial-gradient(ellipse 85% 75% at 50% 40%, black 20%, transparent 70%)",
            opacity: 0.65,
          },
        },
      },
    },
    MuiAppBar: {
      defaultProps: {
        color: "transparent",
        elevation: 0,
      },
      styleOverrides: {
        root: {
          backgroundColor: alpha(brand.midnight, 0.75),
          backdropFilter: "blur(16px)",
          WebkitBackdropFilter: "blur(16px)",
          borderBottom: `1px solid ${alpha(brand.neonCyan, 0.2)}`,
          boxShadow: `0 1px 0 ${alpha(brand.neonCyan, 0.08)}, 0 8px 32px ${alpha(
            brand.midnight,
            0.5,
          )}`,
        },
        colorPrimary: {
          backgroundColor: alpha(brand.midnight, 0.75),
        },
        colorTransparent: {
          backgroundColor: alpha(brand.midnight, 0.75),
        },
      },
    },
    MuiDrawer: {
      styleOverrides: {
        paper: {
          backgroundColor: alpha(brand.midnight, 0.88),
          backdropFilter: "blur(20px)",
          WebkitBackdropFilter: "blur(20px)",
          color: alpha("#fff", 0.88),
          borderRight: `1px solid ${alpha(brand.neonCyan, 0.15)}`,
          boxShadow: `4px 0 24px ${alpha(brand.void, 0.6)}`,
        },
      },
    },
    MuiPaper: {
      styleOverrides: {
        root: {
          backgroundImage: "none",
        },
        outlined: {
          ...glassPanel(brand.neonCyan),
        },
      },
      defaultProps: {
        elevation: 0,
      },
    },
    MuiButton: {
      styleOverrides: {
        root: {
          borderRadius: 10,
          transition:
            "box-shadow 0.2s ease, transform 0.15s ease, background 0.2s ease",
          "&:active": {
            transform: "translateY(1px)",
          },
        },
        containedPrimary: {
          background: `linear-gradient(135deg, ${brand.neonCyan} 0%, ${brand.teal} 100%)`,
          color: brand.void,
          fontWeight: 700,
          boxShadow: neonGlow(brand.neonCyan, 0.35),
          "&:hover": {
            background: `linear-gradient(135deg, #67e8f9 0%, ${brand.neonCyan} 100%)`,
            boxShadow: neonGlow(brand.neonCyan, 0.55),
          },
        },
        containedSecondary: {
          background: `linear-gradient(135deg, ${brand.neonViolet} 0%, ${brand.roseDark} 100%)`,
          boxShadow: neonGlow(brand.neonViolet, 0.3),
          "&:hover": {
            boxShadow: neonGlow(brand.neonViolet, 0.5),
          },
        },
        outlined: {
          borderColor: alpha(brand.neonCyan, 0.45),
          color: brand.neonCyan,
          "&:hover": {
            borderColor: brand.neonCyan,
            backgroundColor: alpha(brand.neonCyan, 0.08),
            boxShadow: neonGlow(brand.neonCyan, 0.2),
          },
        },
      },
    },
    MuiListItemButton: {
      styleOverrides: {
        root: ({ theme: t }) => ({
          borderRadius: 10,
          transition: "background-color 0.15s ease, box-shadow 0.15s ease",
          "&.Mui-selected": {
            backgroundColor: alpha(t.palette.primary.main, 0.1),
            boxShadow: `inset 0 0 0 1px ${alpha(t.palette.primary.main, 0.35)}`,
            "& .MuiListItemIcon-root": {
              color: t.palette.primary.main,
            },
          },
        }),
      },
    },
    MuiChip: {
      styleOverrides: {
        root: {
          fontWeight: 600,
        },
      },
    },
    MuiOutlinedInput: {
      styleOverrides: {
        root: ({ theme: t }) => ({
          borderRadius: 12,
          backgroundColor: alpha(brand.void, 0.5),
          transition: "box-shadow 0.2s ease",
          "&.Mui-focused": {
            boxShadow: neonGlow(t.palette.primary.main, 0.25),
          },
          "&.Mui-focused .MuiOutlinedInput-notchedOutline": {
            borderColor: t.palette.primary.main,
            borderWidth: 1,
          },
        }),
        notchedOutline: {
          borderColor: alpha(brand.neonCyan, 0.25),
        },
      },
    },
    MuiTableCell: {
      styleOverrides: {
        root: {
          borderColor: alpha(brand.neonCyan, 0.08),
        },
        head: {
          fontFamily: headlineFont,
          fontWeight: 600,
          color: brand.neonCyan,
          letterSpacing: "0.06em",
          textTransform: "uppercase",
          fontSize: "0.7rem",
        },
      },
    },
    MuiTableRow: {
      styleOverrides: {
        root: {
          "&:hover": {
            backgroundColor: alpha(brand.neonCyan, 0.04),
          },
        },
      },
    },
    MuiSkeleton: {
      styleOverrides: {
        root: {
          backgroundColor: alpha(brand.neonCyan, 0.08),
        },
      },
    },
    MuiLinearProgress: {
      styleOverrides: {
        root: {
          borderRadius: 8,
          backgroundColor: alpha(brand.neonCyan, 0.1),
        },
        bar: {
          background: `linear-gradient(90deg, ${brand.neonCyan}, ${brand.neonViolet})`,
        },
      },
    },
  },
});
