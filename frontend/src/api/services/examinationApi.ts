import { apiClient } from "../axios";
import { createCrudService } from "../crud";
import { endpoints } from "../endpoints";

export const examTypesApi = createCrudService<Record<string, unknown>>(endpoints.examinations.types);
export const examsApi = createCrudService<Record<string, unknown>>(endpoints.examinations.exams);
export const examSchedulesApi = createCrudService<Record<string, unknown>>(endpoints.examinations.schedules);
export const gradeScalesApi = createCrudService<Record<string, unknown>>(endpoints.examinations.grades);
export const studentMarksApi = createCrudService<Record<string, unknown>>(endpoints.examinations.marks);
export const reportCardsApi = createCrudService<Record<string, unknown>>(endpoints.examinations.reportCards);
export const resultPublicationsApi = createCrudService<Record<string, unknown>>(endpoints.examinations.publications);

export const examinationActionsApi = {
  examSchedules: (id: string | number) => apiClient.get(`exams/${id}/schedules/`).then(r => r.data),
  todaySchedules: () => apiClient.get("exam-schedules/today/").then(r => r.data),
  schedulesByTeacher: (params?: Record<string, unknown>) => apiClient.get("exam-schedules/by_teacher/", { params }).then(r => r.data),
  passingGrades: () => apiClient.get("grade-scales/passing/").then(r => r.data),
  failingGrades: () => apiClient.get("grade-scales/failing/").then(r => r.data),
  marksByStudent: (params?: Record<string, unknown>) => apiClient.get("student-marks/by_student/", { params }).then(r => r.data),
  marksByExam: (params?: Record<string, unknown>) => apiClient.get("student-marks/by_exam/", { params }).then(r => r.data),
  markStatistics: (params?: Record<string, unknown>) => apiClient.get("student-marks/statistics/", { params }).then(r => r.data),
  gradeDistribution: (params?: Record<string, unknown>) => apiClient.get("student-marks/grade_distribution/", { params }).then(r => r.data),
  rankings: (params?: Record<string, unknown>) => apiClient.get("report-cards/rankings/", { params }).then(r => r.data),
  topStudents: (params?: Record<string, unknown>) => apiClient.get("report-cards/top_students/", { params }).then(r => r.data),
  reportCardStatistics: (params?: Record<string, unknown>) => apiClient.get("report-cards/statistics/", { params }).then(r => r.data),
  publishResult: (id: string | number) => apiClient.post(`result-publications/${id}/publish/`).then(r => r.data),
  unpublishResult: (id: string | number) => apiClient.post(`result-publications/${id}/unpublish/`).then(r => r.data),
  publishedResults: (params?: Record<string, unknown>) => apiClient.get("result-publications/published/", { params }).then(r => r.data),
  unpublishedResults: (params?: Record<string, unknown>) => apiClient.get("result-publications/unpublished/", { params }).then(r => r.data),
  dashboardSummary: () => apiClient.get("examination-dashboard/summary/").then(r => r.data),
  dashboardPerformance: (params?: Record<string, unknown>) => apiClient.get("examination-dashboard/performance/", { params }).then(r => r.data),
  dashboardGradeDistribution: (params?: Record<string, unknown>) => apiClient.get("examination-dashboard/grade_distribution/", { params }).then(r => r.data),
  dashboardReportCardStatistics: (params?: Record<string, unknown>) =>apiClient.get("examination-dashboard/report_card_statistics/", { params }).then(r => r.data),
};
