import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { AuthProvider, useAuth } from "./AuthContext";

const getTokenMock = vi.hoisted(() => vi.fn());
const getCurrentUserMock = vi.hoisted(() => vi.fn());
const loginMock = vi.hoisted(() => vi.fn());
const registerMock = vi.hoisted(() => vi.fn());
const logoutMock = vi.hoisted(() => vi.fn());

vi.mock("../services/api", () => ({
  getToken: getTokenMock,
}));

vi.mock("../services/auth", () => ({
  getCurrentUser: getCurrentUserMock,
  login: loginMock,
  register: registerMock,
  logout: logoutMock,
}));

function TestConsumer() {
  const { user, isLoading, login, register, logout } = useAuth();

  return (
    <div>
      <p data-testid="loading">{String(isLoading)}</p>
      <p data-testid="user">{user ? user.username : "none"}</p>
      <button type="button" onClick={() => login("u1", "p1")}>
        login
      </button>
      <button type="button" onClick={() => register("u2", "u2@test.com", "p2")}>
        register
      </button>
      <button type="button" onClick={() => logout()}>
        logout
      </button>
    </div>
  );
}

describe("AuthContext", () => {
  it("skips getCurrentUser when token is missing", async () => {
    getTokenMock.mockReturnValueOnce(null);

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    await waitFor(() => expect(screen.getByTestId("loading")).toHaveTextContent("false"));
    expect(getCurrentUserMock).not.toHaveBeenCalled();
    expect(screen.getByTestId("user")).toHaveTextContent("none");
  });

  it("loads current user when token exists", async () => {
    getTokenMock.mockReturnValueOnce("jwt");
    getCurrentUserMock.mockResolvedValueOnce({ id: 1, username: "ivan", email: "i@test.com" });

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    await waitFor(() => expect(screen.getByTestId("user")).toHaveTextContent("ivan"));
    expect(screen.getByTestId("loading")).toHaveTextContent("false");
  });

  it("logs out when current user fetch fails", async () => {
    getTokenMock.mockReturnValueOnce("jwt");
    getCurrentUserMock.mockRejectedValueOnce(new Error("expired"));

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    await waitFor(() => expect(screen.getByTestId("loading")).toHaveTextContent("false"));
    expect(logoutMock).toHaveBeenCalledTimes(1);
    expect(screen.getByTestId("user")).toHaveTextContent("none");
  });

  it("updates user on login", async () => {
    getTokenMock.mockReturnValueOnce(null);
    loginMock.mockResolvedValueOnce({ id: 7, username: "after-login", email: "a@test.com" });

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    await waitFor(() => expect(screen.getByTestId("loading")).toHaveTextContent("false"));
    fireEvent.click(screen.getByRole("button", { name: "login" }));

    await waitFor(() => expect(screen.getByTestId("user")).toHaveTextContent("after-login"));
  });

  it("updates user on register and clears on logout", async () => {
    getTokenMock.mockReturnValueOnce(null);
    registerMock.mockResolvedValueOnce({ id: 9, username: "after-register", email: "r@test.com" });

    render(
      <AuthProvider>
        <TestConsumer />
      </AuthProvider>,
    );

    await waitFor(() => expect(screen.getByTestId("loading")).toHaveTextContent("false"));
    fireEvent.click(screen.getByRole("button", { name: "register" }));

    await waitFor(() => expect(screen.getByTestId("user")).toHaveTextContent("after-register"));

    fireEvent.click(screen.getByRole("button", { name: "logout" }));
    expect(logoutMock).toHaveBeenCalledTimes(1);
    expect(screen.getByTestId("user")).toHaveTextContent("none");
  });

  it("throws if useAuth is used outside provider", () => {
    function BrokenConsumer() {
      useAuth();
      return null;
    }

    expect(() => render(<BrokenConsumer />)).toThrow("useAuth must be used within AuthProvider");
  });
});
