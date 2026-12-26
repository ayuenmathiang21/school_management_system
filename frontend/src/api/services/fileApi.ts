import { apiClient } from "../axios";
import { createCrudService } from "../crud";
import { endpoints } from "../endpoints";
import type { PaginatedResponse } from "../../types/api";

export interface FileAttachment {
  id: number; file: string; file_name: string; file_type: string; file_size: number;
  description?: string; uploaded_at: string; uploaded_by: number;
}

const attachmentsApi = createCrudService<FileAttachment>(endpoints.core.fileAttachments);

export const fileApi = {
  list: (params?: Record<string, string | number | boolean | undefined>) => attachmentsApi.list(params),
  get: (id: number | string) => attachmentsApi.retrieve(id),
  async upload(file: File, description = "") {
    const form = new FormData();
    form.append("file", file);
    if (description.trim()) form.append("description", description.trim());
    // Do not manually set Content-Type; Axios/browser adds the multipart boundary.
    return (await apiClient.post<FileAttachment>(endpoints.core.fileAttachments, form)).data;
  },
  remove: (id: number | string) => attachmentsApi.remove(id),
};

export type FileAttachmentListResponse = PaginatedResponse<FileAttachment>;
