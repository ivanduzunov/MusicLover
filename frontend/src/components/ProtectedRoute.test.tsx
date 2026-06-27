import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { MemoryRouter, Route, Routes } from "react-router-dom";
import { ProtectedRoute } from "./ProtectedRoute";

const useAuthMock = vi.hoisted(() => vi.fn());

vi.mock("../context/AuthContext", () => ({
  useAuth: useAuthMock,
}));

describe("ProtectedRoute", () => {
  it("shows loading state while auth is loading", () => {
    useAuthMock.mockReturnValue({ user: null, isLoading: true });

    render(
      <MemoryRouter>
        <ProtectedRoute>
          <p>Private</p>
        </ProtectedRoute>
      </MemoryRouter>,
    );

    expect(screen.getByText("Loading authentication...")).toBeInTheDocument();
  });

  it("redirects guests to /login", () => {
    useAuthMock.mockReturnValue({ user: null, isLoading: false });

    render(
      <MemoryRouter initialEntries={["/private"]}>
        <Routes>
          <Route
            path="/private"
            element={
              <ProtectedRoute>
                <p>Private Page</p>
              </ProtectedRoute>
            }
          />
          <Route path="/login" element={<p>Login Page</p>} />
        </Routes>
      </MemoryRouter>,
    );

    expect(screen.getByText("Login Page")).toBeInTheDocument();
    expect(screen.queryByText("Private Page")).not.toBeInTheDocument();
  });

  it("renders children for authenticated users", () => {
    useAuthMock.mockReturnValue({ user: { id: 1, username: "ivan", email: "i@test.com" }, isLoading: false });

    render(
      <MemoryRouter>
        <ProtectedRoute>
          <p>Private Page</p>
        </ProtectedRoute>
      </MemoryRouter>,
    );

    expect(screen.getByText("Private Page")).toBeInTheDocument();
  });
});
