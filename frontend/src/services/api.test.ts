import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { apiRequest, clearToken, getToken, setToken, tokenStorageKey } from "./api";

describe("api service", () => {
  let store: Record<string, string>;

  beforeEach(() => {
    store = {};
    const localStorageMock: Storage = {
      getItem: (key: string) => store[key] ?? null,
      setItem: (key: string, value: string) => {
        store[key] = value;
      },
      removeItem: (key: string) => {
        delete store[key];
      },
      clear: () => {
        store = {};
      },
      key: (index: number) => Object.keys(store)[index] ?? null,
      get length() {
        return Object.keys(store).length;
      },
    };

    vi.stubGlobal("localStorage", localStorageMock);
  });

  afterEach(() => {
    vi.restoreAllMocks();
    vi.unstubAllGlobals();
  });

  it("stores and retrieves token", () => {
    setToken("abc123");
    expect(getToken()).toBe("abc123");

    clearToken();
    expect(getToken()).toBeNull();
  });

  it("sends JSON request with auth header and returns payload", async () => {
    localStorage.setItem(tokenStorageKey, "jwt-token");
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue({
      ok: true,
      status: 200,
      headers: new Headers({ "content-type": "application/json" }),
      json: vi.fn().mockResolvedValue({ items: [1, 2] }),
    } as unknown as Response);

    const result = await apiRequest<{ items: number[] }>("/api/test", { method: "POST" });

    expect(result).toEqual({ items: [1, 2] });
    expect(fetchMock).toHaveBeenCalledTimes(1);

    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toContain("/api/test");
    const headers = options?.headers as Headers;
    expect(headers.get("Content-Type")).toBe("application/json");
    expect(headers.get("Authorization")).toBe("Bearer jwt-token");
  });

  it("throws API message when response is JSON error", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue({
      ok: false,
      status: 401,
      headers: new Headers({ "content-type": "application/json" }),
      json: vi.fn().mockResolvedValue({ message: "Bad token" }),
    } as unknown as Response);

    await expect(apiRequest("/api/test")).rejects.toThrow("Bad token");
  });

  it("throws fallback message on non-JSON errors", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue({
      ok: false,
      status: 500,
      headers: new Headers({ "content-type": "text/plain" }),
      json: vi.fn(),
    } as unknown as Response);

    await expect(apiRequest("/api/test")).rejects.toThrow("Request failed: 500");
  });

  it("returns null payload when successful non-JSON response", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue({
      ok: true,
      status: 204,
      headers: new Headers({ "content-type": "text/plain" }),
      json: vi.fn(),
    } as unknown as Response);

    const result = await apiRequest<null>("/api/empty", { method: "DELETE" });
    expect(result).toBeNull();
  });
});
