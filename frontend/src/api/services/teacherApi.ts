import { apiClient } from "../axios";
import { createCrudService } from "../crud";
import { actionPath, detailPath, endpoints } from "../endpoints";

import type { PaginatedResponse, QueryParams } from "../../types/api";

import type {
  Teacher,
  TeacherDetail,
  TeacherFormData,
  TeacherQualification,
  TeacherExperience,
  TeacherDocument,
  TeacherEmergencyContact,
  TeacherStatusHistory,
} from "../../types/teacher";

/* =========================================================
   Academic assignment types
   ========================================================= */

export type TeacherSubjectAssignment = {
  assignment_id: string | number;
  subject_name?: string;
  subject?: string;
  class_name?: string;
  school_class?: string;
  section_name?: string;
  section?: string;
  [key: string]: unknown;
};

export type TeacherClassAssignment = {
  assignment_id: string | number;
  class_name?: string;
  school_class?: string;
  section_name?: string;
  section?: string;
  [key: string]: unknown;
};

export type TeacherTimetable = {
  timetable_id: string | number;
  weekday?: string;
  start_time?: string;
  end_time?: string;
  subject_name?: string;
  subject?: string;
  class_name?: string;
  school_class?: string;
  section_name?: string;
  section?: string;
  classroom_name?: string;
  classroom?: string;
  [key: string]: unknown;
};

/* =========================================================
   Teacher CRUD
   ========================================================= */

export const teacherApi = {
  async list(params?: QueryParams) {
    return (
      await apiClient.get<PaginatedResponse<Teacher>>(
        endpoints.teachers.teachers,
        { params },
      )
    ).data;
  },

  async retrieve(id: string) {
    return (
      await apiClient.get<TeacherDetail>(
        detailPath(endpoints.teachers.teachers, id),
      )
    ).data;
  },

  async create(form: TeacherFormData) {
    return (
      await apiClient.post<Teacher>(
        endpoints.teachers.teachers,
        toFormData(form),
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        },
      )
    ).data;
  },

  async update(id: string, form: TeacherFormData) {
    return (
      await apiClient.put<Teacher>(
        detailPath(endpoints.teachers.teachers, id),
        toFormData(form),
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        },
      )
    ).data;
  },

  async remove(id: string) {
    await apiClient.delete(
      detailPath(endpoints.teachers.teachers, id),
    );
  },
};

/* =========================================================
   Teacher FormData helper
   ========================================================= */

function toFormData(form: TeacherFormData): FormData {
  const data = new FormData();

  Object.entries(form).forEach(([key, value]) => {
    if (
      value !== null &&
      value !== undefined &&
      value !== ""
    ) {
      if (value instanceof File) {
        data.append(key, value);
      } else {
        data.append(key, String(value));
      }
    }
  });

  return data;
}

/* =========================================================
   Related teacher resources
   ========================================================= */

export const teacherQualificationApi =
  createCrudService<TeacherQualification>(
    endpoints.teachers.qualifications,
  );

export const teacherExperienceApi =
  createCrudService<TeacherExperience>(
    endpoints.teachers.experiences,
  );

export const teacherEmergencyContactApi =
  createCrudService<TeacherEmergencyContact>(
    endpoints.teachers.emergencyContacts,
  );

export const teacherStatusHistoryApi =
  createCrudService<TeacherStatusHistory>(
    endpoints.teachers.statusHistory,
  );

/* =========================================================
   Teacher document API
   ========================================================= */

export const teacherDocumentApi = {
  async list(params?: QueryParams) {
    return (
      await apiClient.get<PaginatedResponse<TeacherDocument>>(
        endpoints.teachers.documents,
        { params },
      )
    ).data;
  },

  async retrieve(id: string) {
    return (
      await apiClient.get<TeacherDocument>(
        detailPath(endpoints.teachers.documents, id),
      )
    ).data;
  },

  async create(form: FormData) {
    return (
      await apiClient.post<TeacherDocument>(
        endpoints.teachers.documents,
        form,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        },
      )
    ).data;
  },

  async update(id: string, form: FormData) {
    return (
      await apiClient.put<TeacherDocument>(
        detailPath(endpoints.teachers.documents, id),
        form,
        {
          headers: {
            "Content-Type": "multipart/form-data",
          },
        },
      )
    ).data;
  },

  async remove(id: string) {
    await apiClient.delete(
      detailPath(endpoints.teachers.documents, id),
    );
  },
};

/* =========================================================
   Teacher status actions
   ========================================================= */

export type TeacherStatusPayload = {
  reason?: string;
  effective_date?: string;
};

export const teacherActionsApi = {
  async activate(
    id: string,
    effective_date?: string,
  ) {
    return (
      await apiClient.post(
        actionPath(
          endpoints.teachers.teachers,
          id,
          "activate",
        ),
        effective_date
          ? { effective_date }
          : {},
      )
    ).data;
  },

  async suspend(
    id: string,
    payload: TeacherStatusPayload,
  ) {
    return (
      await apiClient.post(
        actionPath(
          endpoints.teachers.teachers,
          id,
          "suspend",
        ),
        payload,
      )
    ).data;
  },

  async resign(
    id: string,
    payload: TeacherStatusPayload,
  ) {
    return (
      await apiClient.post(
        actionPath(
          endpoints.teachers.teachers,
          id,
          "resign",
        ),
        payload,
      )
    ).data;
  },

  async retire(
    id: string,
    payload: TeacherStatusPayload,
  ) {
    return (
      await apiClient.post(
        actionPath(
          endpoints.teachers.teachers,
          id,
          "retire",
        ),
        payload,
      )
    ).data;
  },

  async terminate(
    id: string,
    payload: TeacherStatusPayload,
  ) {
    return (
      await apiClient.post(
        actionPath(
          endpoints.teachers.teachers,
          id,
          "terminate",
        ),
        payload,
      )
    ).data;
  },
};

/* =========================================================
   Teacher academic APIs
   ========================================================= */

export const teacherAcademicApi = {
  async subjectAssignments(teacher: string) {
    return (
      await apiClient.get<
        PaginatedResponse<TeacherSubjectAssignment>
      >(
        endpoints.academics.teacherSubjectAssignments,
        {
          params: {
            teacher,
            page_size: 100,
          },
        },
      )
    ).data;
  },

  async classAssignments(teacher: string) {
    return (
      await apiClient.get<
        PaginatedResponse<TeacherClassAssignment>
      >(
        endpoints.academics.classTeacherAssignments,
        {
          params: {
            teacher,
            page_size: 100,
          },
        },
      )
    ).data;
  },

  async timetable(teacher: string) {
    return (
      await apiClient.get<
        PaginatedResponse<TeacherTimetable>
      >(
        endpoints.academics.timetables,
        {
          params: {
            teacher,
            page_size: 100,
          },
        },
      )
    ).data;
  },
};