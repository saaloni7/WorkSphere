import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";

import { dashboardApi } from "@/services/dashboard";
import type { TeamMember, WeeklyComparison } from "@/types";

interface PerformanceState {
  team: TeamMember[];
  weekly: WeeklyComparison[];
  status: "idle" | "loading" | "succeeded" | "failed";
  error: string | null;
}

const initialState: PerformanceState = {
  team: [],
  weekly: [],
  status: "idle",
  error: null,
};

export const fetchTeamPerformanceThunk = createAsyncThunk<
  TeamMember[],
  string,
  { rejectValue: string }
>("performance/fetchTeam", async (projectId, { rejectWithValue }) => {
  try {
    return await dashboardApi.teamPerformance(projectId);
  } catch (err) {
    const message = err instanceof Error ? err.message : "Unable to load team performance";
    return rejectWithValue(message);
  }
});

export const fetchWeeklyPerformanceThunk = createAsyncThunk<
  WeeklyComparison[],
  string,
  { rejectValue: string }
>("performance/fetchWeekly", async (projectId, { rejectWithValue }) => {
  try {
    return await dashboardApi.weeklyPerformance(projectId);
  } catch (err) {
    const message = err instanceof Error ? err.message : "Unable to load weekly comparison";
    return rejectWithValue(message);
  }
});

const performanceSlice = createSlice({
  name: "performance",
  initialState,
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchTeamPerformanceThunk.pending, (state) => {
        state.status = "loading";
        state.error = null;
      })
      .addCase(fetchTeamPerformanceThunk.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.team = action.payload;
      })
      .addCase(fetchTeamPerformanceThunk.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.payload ?? "Unable to load team performance";
      })
      .addCase(fetchWeeklyPerformanceThunk.fulfilled, (state, action) => {
        state.weekly = action.payload;
      });
  },
});

export default performanceSlice.reducer;
