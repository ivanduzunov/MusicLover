import { describe, expect, it, vi } from "vitest";
import { getCurrentUser, login, logout, register } from "./auth";

const apiRequestMock = vi.hoisted(() => vi.fn());
const setTokenMock = vi.hoisted(() => vi.fn());
const clearTokenMock = vi.hoisted(() => vi.fn());

vi.mock("./api", () => ({
  apiRequest: apiRequestMock,
  setToken: setTokenMock,
  clearToken: clearTokenMock,
}));

describe("auth service", () => {
  it("login stores token and returns user", async () => {
    apiRequestMock.mockResolvedValueOnce({
      access_token: "jwt",
      user: { id: 1, username: "ivan", email: "i@test.com" },
    });

    const user = await login("ivan", "pw");

    expect(apiRequestMock).toHaveBeenCalledWith("/api/auth/login", {
      method: "POST",
      body: JSON.stringify({ username: "ivan", password: "pw" }),
    });
    expect(setTokenMock).toHaveBeenCalledWith("jwt");
    expect(user).toEqual({ id: 1, username: "ivan", email: "i@test.com" });
  });

  it("register stores token and returns user", async () => {
    apiRequestMock.mockResolvedValueOnce({
      access_token: "jwt2",
      user: { id: 2, username: "new", email: "n@test.com" },
    });

    const user = await register("new", "n@test.com", "pw");

    expect(apiRequestMock).toHaveBeenCalledWith("/api/auth/register", {
      method: "POST",
      body: JSON.stringify({ username: "new", email: "n@test.com", password: "pw" }),
    });
    expect(setTokenMock).toHaveBeenCalledWith("jwt2");
    expect(user).toEqual({ id: 2, username: "new", email: "n@test.com" });
  });

  it("getCurrentUser calls me endpoint", async () => {
    const payload = { id: 3, username: "me", email: "me@test.com" };
    apiRequestMock.mockResolvedValueOnce(payload);

    await expect(getCurrentUser()).resolves.toEqual(payload);
    expect(apiRequestMock).toHaveBeenCalledWith("/api/auth/me");
  });

  it("logout clears token", () => {
    logout();
    expect(clearTokenMock).toHaveBeenCalledTimes(1);
  });
});
