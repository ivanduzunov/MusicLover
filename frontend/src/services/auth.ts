import { apiRequest, clearToken, setToken } from "./api";
import type { User } from "../types/models";

interface AuthResponse {
  access_token: string;
  user: User;
}

export async function login(username: string, password: string): Promise<User> {
  const data = await apiRequest<AuthResponse>("/api/auth/login", {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
  setToken(data.access_token);
  return data.user;
}

export async function register(username: string, email: string, password: string): Promise<User> {
  const data = await apiRequest<AuthResponse>("/api/auth/register", {
    method: "POST",
    body: JSON.stringify({ username, email, password }),
  });
  setToken(data.access_token);
  return data.user;
}

export async function getCurrentUser(): Promise<User> {
  return apiRequest<User>("/api/auth/me");
}

export function logout(): void {
  clearToken();
}
