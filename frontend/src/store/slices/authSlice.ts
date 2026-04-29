import { createAsyncThunk, createSlice, type PayloadAction } from "@reduxjs/toolkit";

import {
  ACCESS_TOKEN_KEY,
  REFRESH_TOKEN_KEY,
} from "@/utils/constants";
import { authApi } from "@/services/auth";
import type {
  AuthTokens,
  GitHubAuthPayload,
  LoginPayload,
  RegisterPayload,
  User,
} from "@/types";

interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  status: "idle" | "loading" | "succeeded" | "failed";
  error: string | null;
  initialized: boolean;
}

const initialState: AuthState = {
  user: null,
  accessToken: localStorage.getItem(ACCESS_TOKEN_KEY),
  refreshToken: localStorage.getItem(REFRESH_TOKEN_KEY),
  status: "idle",
  error: null,
  initialized: false,
};

function persistTokens(tokens: AuthTokens) {
  localStorage.setItem(ACCESS_TOKEN_KEY, tokens.access_token);
  localStorage.setItem(REFRESH_TOKEN_KEY, tokens.refresh_token);
}

function clearTokens() {
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
}

export const loginThunk = createAsyncThunk<
  { tokens: AuthTokens; user: User },
  LoginPayload,
  { rejectValue: string }
>("auth/login", async (payload, { rejectWithValue }) => {
  try {
    const tokens = await authApi.login(payload);
    persistTokens(tokens);
    const user = await authApi.me();
    return { tokens, user };
  } catch (err) {
    const message = err instanceof Error ? err.message : "Unable to log in";
    return rejectWithValue(message);
  }
});

export const registerThunk = createAsyncThunk<
  { tokens: AuthTokens; user: User },
  RegisterPayload,
  { rejectValue: string }
>("auth/register", async (payload, { rejectWithValue }) => {
  try {
    const tokens = await authApi.register(payload);
    persistTokens(tokens);
    const user = await authApi.me();
    return { tokens, user };
  } catch (err) {
    const message = err instanceof Error ? err.message : "Unable to register";
    return rejectWithValue(message);
  }
});

export const githubLoginThunk = createAsyncThunk<
  { tokens: AuthTokens; user: User },
  GitHubAuthPayload,
  { rejectValue: string }
>("auth/githubLogin", async (payload, { rejectWithValue }) => {
  try {
    const tokens = await authApi.githubExchange(payload);
    persistTokens(tokens);
    const user = await authApi.me();
    return { tokens, user };
  } catch (err) {
    const message = err instanceof Error ? err.message : "GitHub sign-in failed";
    return rejectWithValue(message);
  }
});

export const fetchMeThunk = createAsyncThunk<User | null, void, { rejectValue: string }>(
  "auth/fetchMe",
  async (_, { rejectWithValue }) => {
    const access = localStorage.getItem(ACCESS_TOKEN_KEY);
    if (!access) return null;
    try {
      return await authApi.me();
    } catch (err) {
      const message = err instanceof Error ? err.message : "Session expired";
      return rejectWithValue(message);
    }
  },
);

const authSlice = createSlice({
  name: "auth",
  initialState,
  reducers: {
    logout(state) {
      state.user = null;
      state.accessToken = null;
      state.refreshToken = null;
      state.status = "idle";
      state.error = null;
      clearTokens();
    },
    setTokens(state, action: PayloadAction<AuthTokens>) {
      state.accessToken = action.payload.access_token;
      state.refreshToken = action.payload.refresh_token;
      persistTokens(action.payload);
    },
    setUser(state, action: PayloadAction<User>) {
      state.user = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(loginThunk.pending, (state) => {
        state.status = "loading";
        state.error = null;
      })
      .addCase(loginThunk.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.user = action.payload.user;
        state.accessToken = action.payload.tokens.access_token;
        state.refreshToken = action.payload.tokens.refresh_token;
        state.initialized = true;
      })
      .addCase(loginThunk.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.payload ?? "Unable to log in";
      })
      .addCase(registerThunk.pending, (state) => {
        state.status = "loading";
        state.error = null;
      })
      .addCase(registerThunk.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.user = action.payload.user;
        state.accessToken = action.payload.tokens.access_token;
        state.refreshToken = action.payload.tokens.refresh_token;
        state.initialized = true;
      })
      .addCase(registerThunk.rejected, (state, action) => {
        state.status = "failed";
        state.error = action.payload ?? "Unable to register";
      })
      .addCase(githubLoginThunk.fulfilled, (state, action) => {
        state.status = "succeeded";
        state.user = action.payload.user;
        state.accessToken = action.payload.tokens.access_token;
        state.refreshToken = action.payload.tokens.refresh_token;
        state.initialized = true;
      })
      .addCase(fetchMeThunk.pending, (state) => {
        if (!state.initialized) state.status = "loading";
      })
      .addCase(fetchMeThunk.fulfilled, (state, action) => {
        state.user = action.payload;
        state.initialized = true;
        state.status = action.payload ? "succeeded" : "idle";
      })
      .addCase(fetchMeThunk.rejected, (state) => {
        state.user = null;
        state.accessToken = null;
        state.refreshToken = null;
        state.initialized = true;
        clearTokens();
      });
  },
});

export const { logout, setTokens, setUser } = authSlice.actions;
export default authSlice.reducer;
