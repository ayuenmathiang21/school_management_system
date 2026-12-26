import { apiClient } from "../axios";
import { createCrudService } from "../crud";
import { actionPath, endpoints } from "../endpoints";
import type { QueryParams } from "../../types/api";

export const departmentApi = createCrudService(endpoints.academics.departments);
export const academicYearApi = createCrudService(endpoints.academics.academicYears);
export const termApi = createCrudService(endpoints.academics.terms);
export const classroomApi = createCrudService(endpoints.academics.classrooms);
export const schoolClassApi = createCrudService(endpoints.academics.classes);
export const sectionApi = createCrudService(endpoints.academics.sections);
export const subjectCategoryApi = createCrudService(endpoints.academics.subjectCategories);
export const subjectApi = createCrudService(endpoints.academics.subjects);
export const teacherSubjectAssignmentApi = createCrudService(endpoints.academics.teacherSubjectAssignments);
export const classTeacherAssignmentApi = createCrudService(endpoints.academics.classTeacherAssignments);
export const studentEnrollmentApi = createCrudService(endpoints.academics.studentEnrollments);
export const studentPromotionApi = createCrudService(endpoints.academics.studentPromotions);
export const timetableApi = createCrudService(endpoints.academics.timetables);

export const academicActionsApi = {
  async setCurrentAcademicYear(id: number | string) { return (await apiClient.post(actionPath(endpoints.academics.academicYears, id, "set_current"))).data; },
  async sectionStudents(id: number | string) { return (await apiClient.get(`${actionPath(endpoints.academics.sections, id, "students")}`)).data; },
  async subjectTeachers(id: number | string) { return (await apiClient.get(`${actionPath(endpoints.academics.subjects, id, "teachers")}`)).data; },
  async teacherAssignmentsByTeacher(params?: QueryParams) { return (await apiClient.get(`${endpoints.academics.teacherSubjectAssignments}by_teacher/`, { params })).data; },
  async teacherAssignmentsByClass(params?: QueryParams) { return (await apiClient.get(`${endpoints.academics.teacherSubjectAssignments}by_class/`, { params })).data; },
  async enrollmentsByStudent(params?: QueryParams) { return (await apiClient.get(`${endpoints.academics.studentEnrollments}by_student/`, { params })).data; },
  async enrollmentsByClass(params?: QueryParams) { return (await apiClient.get(`${endpoints.academics.studentEnrollments}by_class/`, { params })).data; },
  async applyPromotion(id: number | string) { return (await apiClient.post(actionPath(endpoints.academics.studentPromotions, id, "apply"))).data; },
  async timetableByTeacher(params?: QueryParams) { return (await apiClient.get(`${endpoints.academics.timetables}by_teacher/`, { params })).data; },
  async timetableByClass(params?: QueryParams) { return (await apiClient.get(`${endpoints.academics.timetables}by_class/`, { params })).data; },
  async timetableBySection(params?: QueryParams) { return (await apiClient.get(`${endpoints.academics.timetables}by_section/`, { params })).data; },
  async timetableByClassroom(params?: QueryParams) { return (await apiClient.get(`${endpoints.academics.timetables}by_classroom/`, { params })).data; },
  async timetableByWeekday(params?: QueryParams) { return (await apiClient.get(`${endpoints.academics.timetables}by_weekday/`, { params })).data; },
};
