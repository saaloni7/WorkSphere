import { createSlice, nanoid, type PayloadAction } from "@reduxjs/toolkit";

export type ToastVariant = "info" | "success" | "warning" | "danger";

export interface Toast {
  id: string;
  title: string;
  description?: string;
  variant: ToastVariant;
  createdAt: number;
}

interface UIState {
  sidebarOpen: boolean;
  theme: "dark" | "light";
  toasts: Toast[];
}

const initialState: UIState = {
  sidebarOpen: false,
  theme: "dark",
  toasts: [],
};

const uiSlice = createSlice({
  name: "ui",
  initialState,
  reducers: {
    toggleSidebar(state, action: PayloadAction<boolean | undefined>) {
      state.sidebarOpen = action.payload ?? !state.sidebarOpen;
    },
    setTheme(state, action: PayloadAction<UIState["theme"]>) {
      state.theme = action.payload;
    },
    showToast: {
      reducer(state, action: PayloadAction<Toast>) {
        state.toasts.push(action.payload);
      },
      prepare(payload: { title: string; description?: string; variant?: ToastVariant }) {
        return {
          payload: {
            id: nanoid(),
            title: payload.title,
            description: payload.description,
            variant: payload.variant ?? "info",
            createdAt: Date.now(),
          } satisfies Toast,
        };
      },
    },
    dismissToast(state, action: PayloadAction<string>) {
      state.toasts = state.toasts.filter((t) => t.id !== action.payload);
    },
  },
});

export const { toggleSidebar, setTheme, showToast, dismissToast } = uiSlice.actions;
export default uiSlice.reducer;
