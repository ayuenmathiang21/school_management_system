import { apiClient } from "./axios";
import type { PaginatedResponse, QueryParams } from "../types/api";

export interface CrudService<T, Create = Partial<T>, Update = Partial<Create>> {
  list(params?: QueryParams): Promise<PaginatedResponse<T>>;
  retrieve(id: number | string): Promise<T>;
  create(payload: Create): Promise<T>;
  update(id: number | string, payload: Update): Promise<T>;
  patch(id: number | string, payload: Partial<Update>): Promise<T>;
  remove(id: number | string): Promise<void>;
}

export function createCrudService<T, Create = Partial<T>, Update = Partial<Create>>(
  path: string,
): CrudService<T, Create, Update> {
  return {
    async list(params) { return (await apiClient.get<PaginatedResponse<T>>(path, { params })).data; },
    async retrieve(id) { return (await apiClient.get<T>(`${path}${encodeURIComponent(String(id))}/`)).data; },
    async create(payload) { return (await apiClient.post<T>(path, payload)).data; },
    async update(id, payload) { return (await apiClient.put<T>(`${path}${encodeURIComponent(String(id))}/`, payload)).data; },
    async patch(id, payload) { return (await apiClient.patch<T>(`${path}${encodeURIComponent(String(id))}/`, payload)).data; },
    async remove(id) { await apiClient.delete(`${path}${encodeURIComponent(String(id))}/`); },
  };
}

export async function getBlob(path: string, params?: QueryParams): Promise<Blob> {
  return (await apiClient.get<Blob>(path, { params, responseType: "blob" })).data;
}
