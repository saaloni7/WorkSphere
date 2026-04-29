import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";

import { projectsApi } from "@/services/projects";
import { SELECTED_PROJECT_KEY } from "@/utils/constants";
import type { Project } from "@/types";

interface ProjectState {
  items: Project[];
  selectedId: string | null;
  status: "idle" | "loading" | "succeeded" | "failed";
  error: string | null;
}

const initialState: ProjectState = {
  items: [],
  selectedId: localStorage.getItem(SELECTED_PROJECT_KEY),
  status: "idle",
  error: null,
};

export const fetchProjectsThunk = createAsyncThunk<Project[], void, { rejectValue: string }>(
  "project/fetchAll",
  async (_, { rejectWithValue }) => {
    try {
      return await projectsApi.list();
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unable to load projects";
      return rejectWithValue(message);
    }
  },
);

const projectSlice = createSlice({
  name: "project",
  initialState,
  reducers: {
    selectProject(state, action: PayloadAction<string | null>) {
      state.selectedId = action.payload;
      if (action.payload) {
        localStorage.setItem(SELECTED_PROJECT_KEY, action.payload);
      } else {
        localStorage.removeItem(SELECTED_PROJECT_KEY);
      }
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchProjectsThunk.pending, (state) => {
        state.status = "loading";
        state.error = null;
      })
      .addCase(fetchProjectsThunk.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.items = action.payload;
        if (!state.selectedId && action.payload.length > 0) {
          state.selectedId = action.payload[0].id;
          localStorage.setItem(SELECTED_PROJECT_KEY, state.selectedId);
        }
      })
      .addCase(fetchProjectsThunk.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.payload ?? "Unable to load projects";
      });
  },
});

export const { selectProject } = projectSlice.actions;
export default projectSlice.reducer;
