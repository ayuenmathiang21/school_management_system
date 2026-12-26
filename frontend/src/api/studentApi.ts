import { apiClient } from "./axios";
import type { PaginatedResponse } from "../types/api";
import { actionPath, endpoints } from "./endpoints";
import type { Student, StudentDetail, StudentFormData, StudentUpdateData, StudentListParams } from "../types/student";

const studentPath = (id: string | number) => `${endpoints.students.students}${encodeURIComponent(String(id))}/`;

export const studentApi = {
  async list(params?: StudentListParams): Promise<PaginatedResponse<Student>> {
    return (await apiClient.get<PaginatedResponse<Student>>(endpoints.students.students, { params })).data;
  },
  async get(id: string | number): Promise<StudentDetail> {
    return (await apiClient.get<StudentDetail>(studentPath(id))).data;
  },
  async create(data: StudentFormData | FormData): Promise<Student> {
    return (await apiClient.post<Student>(endpoints.students.students, data)).data;
  },
  async update(id: string | number, data: StudentUpdateData | FormData): Promise<Student> {
    return (await apiClient.patch<Student>(studentPath(id), data)).data;
  },
  async remove(id: string | number): Promise<void> {
    await apiClient.delete(studentPath(id));
  },
  async graduate(id: string | number, effectiveDate?: string): Promise<{ message: string }> {
    return (await apiClient.post(actionPath(endpoints.students.students, id, "graduate"), effectiveDate ? { effective_date: effectiveDate } : {})).data;
  },
  async suspend(id: string | number, reason?: string, effectiveDate?: string): Promise<{ message: string }> {
    return (await apiClient.post(actionPath(endpoints.students.students, id, "suspend"), { reason: reason ?? "", ...(effectiveDate ? { effective_date: effectiveDate } : {}) })).data;
  },
  async withdraw(id: string | number, reason?: string, effectiveDate?: string): Promise<{ message: string }> {
    return (await apiClient.post(actionPath(endpoints.students.students, id, "withdraw"), { reason: reason ?? "", ...(effectiveDate ? { effective_date: effectiveDate } : {}) })).data;
  },
  async activate(id: string | number, effectiveDate?: string): Promise<{ message: string }> {
    return (await apiClient.post(actionPath(endpoints.students.students, id, "activate"), effectiveDate ? { effective_date: effectiveDate } : {})).data;
  },
};

export const studentRelatedApi = {
  async parents(studentId: string): Promise<PaginatedResponse<Record<string, unknown>>> {
    return (await apiClient.get<PaginatedResponse<Record<string, unknown>>>(endpoints.students.studentParents, { params: { student: studentId } })).data;
  },
  async medical(studentId: string) {
    return (await apiClient.get<PaginatedResponse<Record<string, unknown>>>(endpoints.students.medicalRecords, { params: { student: studentId } })).data;
  },
  async documents(studentId: string) {
    return (await apiClient.get<PaginatedResponse<Record<string, unknown>>>(endpoints.students.documents, { params: { student: studentId } })).data;
  },
  async emergencyContacts(studentId: string) {
    return (await apiClient.get<PaginatedResponse<Record<string, unknown>>>(endpoints.students.emergencyContacts, { params: { student: studentId } })).data;
  },
  async statusHistory(studentId: string) {
    return (await apiClient.get<PaginatedResponse<Record<string, unknown>>>(endpoints.students.statusHistory, { params: { student: studentId } })).data;
  },
};

