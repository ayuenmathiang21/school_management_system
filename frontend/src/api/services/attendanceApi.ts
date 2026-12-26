import { apiClient } from "../axios";
import { createCrudService } from "../crud";
import { endpoints } from "../endpoints";
import type { QueryParams } from "../../types/api";

export const attendanceSessionApi = createCrudService(endpoints.attendance.sessions);
export const attendanceRecordApi = createCrudService(endpoints.attendance.records);
export const teacherAttendanceApi = createCrudService(endpoints.attendance.teacher);
export const attendanceSummaryApi = createCrudService(endpoints.attendance.summary);

export const attendanceActionsApi = {
  async sessionRecords(id: number | string) { return (await apiClient.get(`${endpoints.attendance.sessions}${id}/records/`)).data; },
  async studentRecords(params?: QueryParams) { return (await apiClient.get(`${endpoints.attendance.records}by_student/`, { params })).data; },
  async studentRecordSummary(params?: QueryParams) { return (await apiClient.get(`${endpoints.attendance.records}summary/`, { params })).data; },
  async teacherRecords(params?: QueryParams) { return (await apiClient.get(`${endpoints.attendance.teacher}by_teacher/`, { params })).data; },
  async teacherSummary(params?: QueryParams) { return (await apiClient.get(`${endpoints.attendance.teacher}summary/`, { params })).data; },
  async studentSummary(params?: QueryParams) { return (await apiClient.get(`${endpoints.attendance.summary}by_student/`, { params })).data; },
  async statistics(params?: QueryParams) { return (await apiClient.get(`${endpoints.attendance.summary}statistics/`, { params })).data; },
};
