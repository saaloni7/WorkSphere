import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";

import { dashboardApi } from "@/services/dashboard";
import type { DashboardMetrics } from "@/types";

interface MetricsState {
  data: DashboardMetrics | null;
  lastUpdated: number | null;
  status: "idle" | "loading" | "succeeded" | "failed";
  error: string | null;
}

const initialState: MetricsState = {
  data: null,
  lastUpdated: null,
  status: "idle",
  error: null,
};

export const fetchDashboardThunk = createAsyncThunk<
  DashboardMetrics,
  string,
  { rejectValue: string }
>("metrics/fetchDashboard", async (projectId, { rejectWithValue }) => {
  try {
    return await dashboardApi.dashboard(projectId);
  } catch (err) {
    const message = err instanceof Error ? err.message : "Unable to load dashboard";
    return rejectWithValue(message);
  }
});

const metricsSlice = createSlice({
  name: "metrics",
  initialState,
  reducers: {
    invalidate(state) {
      state.lastUpdated = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchDashboardThunk.pending, (state) => {
        state.status = "loading";
        state.error = null;
      })
      .addCase(fetchDashboardThunk.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.data = action.payload;
        state.lastUpdated = Date.now();
      })
      .addCase(fetchDashboardThunk.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.payload ?? "Unable to load dashboard";
      });
  },
});

export const { invalidate } = metricsSlice.actions;
export default metricsSlice.reducer;
