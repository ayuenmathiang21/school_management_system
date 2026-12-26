/** Centralized public Vite environment configuration. */
const rawApiBaseUrl = import.meta.env.VITE_API_BASE_URL;

if (import.meta.env.PROD && !rawApiBaseUrl) {
  throw new Error("VITE_API_BASE_URL must be defined for production builds.");
}

export const env = {
  apiBaseUrl: (rawApiBaseUrl ?? "http://localhost:8000/api").replace(/\/$/, ""),
  appName: import.meta.env.VITE_APP_NAME ?? "School Management System",
  appVersion: import.meta.env.VITE_APP_VERSION ?? "0.1.0",
} as const;
