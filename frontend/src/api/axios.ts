import axios, { type AxiosError, type InternalAxiosRequestConfig } from "axios";
import { env } from "../config";
import { endpoints } from "./endpoints";
import type { RefreshResponse } from "../types/auth";

const API_BASE_URL = `${env.apiBaseUrl.replace(/\/$/, "")}/`;
const GET_CACHE_TTL_MS = 15_000;
const getCache = new Map<string, { expiresAt: number; data: unknown }>();

function cacheKey(url: string, params: unknown) {
  const query = params && typeof params === "object" ? Object.entries(params as Record<string, unknown>)
    .filter(([, value]) => value !== undefined && value !== null && value !== "")
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([key, value]) => `${encodeURIComponent(key)}=${encodeURIComponent(String(value))}`).join("&") : "";
  return `${url}${query ? `?${query}` : ""}`;
}

function invalidateGetCache(url?: string) {
  if (!url) { getCache.clear(); return; }
  const normalized = url.replace(/^\//, "");
  for (const key of getCache.keys()) {
    if (key.startsWith(normalized) || key.startsWith(`${normalized}?`)) getCache.delete(key);
  }
}

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: { Accept: "application/json" },
  timeout: 30000,
});

interface RetryRequestConfig extends InternalAxiosRequestConfig { _retry?: boolean; }
let refreshPromise: Promise<string> | null = null;
let refreshTokenValue: string | null = null;

const TOKEN_STORAGE = window.sessionStorage;

export const getAccessToken = () => TOKEN_STORAGE.getItem("access_token");
export const getRefreshToken = () => refreshTokenValue ?? TOKEN_STORAGE.getItem("refresh_token");

export function setTokens(access: string, refresh?: string) {
  TOKEN_STORAGE.setItem("access_token", access);
  if (refresh !== undefined) {
    refreshTokenValue = refresh;
    TOKEN_STORAGE.setItem("refresh_token", refresh);
  }
}

export function clearTokens() {
  refreshTokenValue = null;
  TOKEN_STORAGE.removeItem("access_token");
  TOKEN_STORAGE.removeItem("refresh_token");
}

apiClient.interceptors.request.use((config) => {
  if (config.method?.toLowerCase() === "get" && config.url) {
    const key = cacheKey(config.url, config.params);
    const cached = getCache.get(key);
    if (cached && cached.expiresAt > Date.now()) {
      config.adapter = async () => ({
        data: cached.data, status: 200, statusText: "OK", headers: {}, config, request: undefined,
      });
    } else if (cached) {
      getCache.delete(key);
    }
  }
  const token = getAccessToken();
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export async function refreshAccessToken(): Promise<string> {
  const refresh = getRefreshToken();
  if (!refresh) throw new Error("No refresh token available");

  const response = await axios.post<RefreshResponse>(
    `${API_BASE_URL}${endpoints.auth.refresh}`,
    { refresh },
    { headers: { Accept: "application/json" }, timeout: 30000 },
  );

  setTokens(response.data.access, response.data.refresh);
  return response.data.access;
}

apiClient.interceptors.response.use(
  (response) => {
    const method = response.config.method?.toLowerCase();
    if (method === "get" && response.config.url && response.status >= 200 && response.status < 300) {
      getCache.set(cacheKey(response.config.url, response.config.params), { expiresAt: Date.now() + GET_CACHE_TTL_MS, data: response.data });
    } else if (method && method !== "get") {
      invalidateGetCache();
    }
    return response;
  },
  async (error: AxiosError) => {
    const originalRequest = error.config as RetryRequestConfig | undefined;
    const isRefreshRequest = originalRequest?.url?.includes(endpoints.auth.refresh);

    if (error.response?.status !== 401 || !originalRequest || originalRequest._retry || isRefreshRequest) {
      return Promise.reject(error);
    }

    if (!getRefreshToken()) {
      clearTokens();
      window.dispatchEvent(new Event("auth:expired"));
      return Promise.reject(error);
    }

    originalRequest._retry = true;
    try {
      refreshPromise ??= refreshAccessToken().finally(() => { refreshPromise = null; });
      const access = await refreshPromise;
      originalRequest.headers.Authorization = `Bearer ${access}`;
      return apiClient(originalRequest);
    } catch (refreshError) {
      clearTokens();
      window.dispatchEvent(new Event("auth:expired"));
      return Promise.reject(refreshError);
    }
  },
);
