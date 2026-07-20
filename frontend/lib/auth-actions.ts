import { AxiosError } from "axios";

import { apiClient } from "@/lib/api-client";
import { useAuthStore } from "@/lib/auth-store";
import type { ApiError, TokenResponse, User } from "@/types/api";

export function extractApiErrorMessage(error: unknown, fallback: string): string {
  if (error instanceof AxiosError) {
    const data = error.response?.data as ApiError | undefined;
    if (data?.message) return data.message;
  }
  return fallback;
}

export async function login(email: string, password: string): Promise<User> {
  const { data: tokens } = await apiClient.post<TokenResponse>("/auth/login", {
    email,
    password,
  });
  useAuthStore.getState().setTokens(tokens.access_token, tokens.refresh_token);

  const { data: user } = await apiClient.get<User>("/auth/me");
  useAuthStore.getState().setUser(user);
  return user;
}

export async function register(full_name: string, email: string, password: string): Promise<void> {
  await apiClient.post<User>("/auth/register", { full_name, email, password });
}

export function logout(): void {
  useAuthStore.getState().clear();
}
