import axios from "axios";
import type { ApiError } from "../types/api";

export function normalizeApiError(error: unknown): ApiError {
  if (!axios.isAxiosError(error)) {
    return { message: error instanceof Error ? error.message : "An unexpected error occurred." };
  }

  const data = error.response?.data as Record<string, unknown> | undefined;
  const fieldErrors: Record<string, string[]> = {};

  if (data) {
    for (const [field, value] of Object.entries(data)) {
      if (field === "detail" || field === "message") continue;
      fieldErrors[field] = Array.isArray(value) ? value.map(String) : [String(value)];
    }
  }

  const message = typeof data?.detail === "string"
    ? data.detail
    : typeof data?.message === "string"
      ? data.message
      : error.message || "Request failed.";

  return {
    status: error.response?.status,
    message,
    fieldErrors: Object.keys(fieldErrors).length ? fieldErrors : undefined,
    data,
  };
}
