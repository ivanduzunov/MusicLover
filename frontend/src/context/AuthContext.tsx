import { createContext, useContext, useEffect, useMemo, useState } from "react";
import type { PropsWithChildren } from "react";
import type { User } from "../types/models";
import { getToken } from "../services/api";
import { getCurrentUser, login as loginRequest, logout as logoutRequest, register as registerRequest } from "../services/auth";

interface AuthContextValue {
  user: User | null;
  isLoading: boolean;
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: PropsWithChildren) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const token = getToken();
    if (!token) {
      setIsLoading(false);
      return;
    }

    getCurrentUser()
      .then((fetched) => setUser(fetched))
      .catch(() => logoutRequest())
      .finally(() => setIsLoading(false));
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      isLoading,
      login: async (username: string, password: string) => {
        const nextUser = await loginRequest(username, password);
        setUser(nextUser);
      },
      register: async (username: string, email: string, password: string) => {
        const nextUser = await registerRequest(username, email, password);
        setUser(nextUser);
      },
      logout: () => {
        logoutRequest();
        setUser(null);
      },
    }),
    [isLoading, user],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within AuthProvider");
  }
  return context;
}
