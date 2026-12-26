export interface PaginatedResponse<T> {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
}

export interface ApiErrorResponse {
  detail?: string;
  message?: string;
  [key: string]: unknown;
}

export interface ApiError {
  status?: number;
  message: string;
  fieldErrors?: Record<string, string[]>;
  data?: unknown;
}

export interface QueryParams {
  page?: number;
  page_size?: number;
  search?: string;
  ordering?: string;
  [key: string]: string | number | boolean | undefined;
}

export interface ListState<T> {
  data: T[];
  count: number;
  next: string | null;
  previous: string | null;
  loading: boolean;
  error: string | null;
}
