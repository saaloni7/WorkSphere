import { configureStore } from "@reduxjs/toolkit";

import authReducer from "./slices/authSlice";
import metricsReducer from "./slices/metricsSlice";
import performanceReducer from "./slices/performanceSlice";
import projectReducer from "./slices/projectSlice";
import taskReducer from "./slices/taskSlice";
import uiReducer from "./slices/uiSlice";

export const store = configureStore({
  reducer: {
    auth: authReducer,
    project: projectReducer,
    task: taskReducer,
    performance: performanceReducer,
    metrics: metricsReducer,
    ui: uiReducer,
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({
      serializableCheck: {
        ignoredActions: ["ui/showToast"],
      },
    }),
  devTools: import.meta.env.MODE !== "production",
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
