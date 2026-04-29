export const themeColors = {
  primary: "#4F7CFF",
  success: "#22C55E",
  warning: "#FACC15",
  danger: "#EF4444",
  info: "#22D3EE",
  orange: "#F59E0B",
  purple: "#A855F7",
  gray: "#6B7280",
  dark: {
    bg: "#0B1220",
    surface: "#111A2E",
    hover: "#1F2937",
    border: "#374151",
    textSecondary: "#6B7280",
    textMuted: "#9CA3AF",
    textLight: "#D1D5DB",
    textPrimary: "#E5E7EB",
  },
} as const;

export const chartPalette = {
  toDo: themeColors.primary,
  inProgress: themeColors.orange,
  done: themeColors.success,
  overdue: themeColors.danger,
  pending: themeColors.warning,
  highPriority: themeColors.purple,
  mediumPriority: themeColors.orange,
  lowPriority: themeColors.primary,
  planned: "#60A5FA",
  actual: "#34D399",
  onTrack: "#10B981",
  atRisk: "#F59E0B",
  notStarted: "#6B7280",
} as const;

export const iconBgPalette = {
  blue: "#EDF2FF",
  green: "#ECFDF5",
  purple: "#F3E8FF",
  red: "#FEF2F2",
  orange: "#FFFBEB",
  cyan: "#ECFEFF",
} as const;

export type ThemeColor = keyof typeof themeColors;
