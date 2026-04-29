import { createAsyncThunk, createSlice } from "@reduxjs/toolkit";

import { tasksApi } from "@/services/tasks";
import type { Task, TaskCreatePayload, TaskStatus, TaskUpdatePayload } from "@/types";

interface TasksState {
  items: Task[];
  status: "idle" | "loading" | "succeeded" | "failed";
  error: string | null;
}

const initialState: TasksState = {
  items: [],
  status: "idle",
  error: null,
};

export const fetchTasksThunk = createAsyncThunk<
  Task[],
  { projectId?: string; status?: TaskStatus; assignedTo?: string },
  { rejectValue: string }
>("task/fetch", async (params, { rejectWithValue }) => {
  try {
    return await tasksApi.list(params);
  } catch (err) {
    const message = err instanceof Error ? err.message : "Unable to load tasks";
    return rejectWithValue(message);
  }
});

export const createTaskThunk = createAsyncThunk<Task, TaskCreatePayload, { rejectValue: string }>(
  "task/create",
  async (payload, { rejectWithValue }) => {
    try {
      return await tasksApi.create(payload);
    } catch (err) {
      const message = err instanceof Error ? err.message : "Unable to create task";
      return rejectWithValue(message);
    }
  },
);

export const updateTaskStatusThunk = createAsyncThunk<
  Task,
  { id: string; status: TaskStatus },
  { rejectValue: string }
>("task/updateStatus", async ({ id, status }, { rejectWithValue }) => {
  try {
    return await tasksApi.updateStatus(id, status);
  } catch (err) {
    const message = err instanceof Error ? err.message : "Unable to update task";
    return rejectWithValue(message);
  }
});

export const updateTaskThunk = createAsyncThunk<
  Task,
  { id: string; payload: TaskUpdatePayload },
  { rejectValue: string }
>("task/update", async ({ id, payload }, { rejectWithValue }) => {
  try {
    return await tasksApi.update(id, payload);
  } catch (err) {
    const message = err instanceof Error ? err.message : "Unable to update task";
    return rejectWithValue(message);
  }
});

const taskSlice = createSlice({
  name: "task",
  initialState,
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchTasksThunk.pending, (state) => {
        state.status = "loading";
        state.error = null;
      })
      .addCase(fetchTasksThunk.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.items = action.payload;
      })
      .addCase(fetchTasksThunk.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.payload ?? "Unable to load tasks";
      })
      .addCase(createTaskThunk.fulfilled, (state, action) => {
        state.items.unshift(action.payload);
      })
      .addCase(updateTaskStatusThunk.fulfilled, (state, action) => {
        const index = state.items.findIndex((t) => t.id === action.payload.id);
        if (index >= 0) state.items[index] = action.payload;
      })
      .addCase(updateTaskThunk.fulfilled, (state, action) => {
        const index = state.items.findIndex((t) => t.id === action.payload.id);
        if (index >= 0) state.items[index] = action.payload;
      });
  },
});

export default taskSlice.reducer;
