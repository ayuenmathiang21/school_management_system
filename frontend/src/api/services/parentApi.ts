
import { apiClient } from "../axios";
import { createCrudService } from "../crud";
import { endpoints } from "../endpoints";
import type { PaginatedResponse, QueryParams } from "../../types/api";
import type {
  Parent,
  ParentFormData,
  StudentParentRelationship,
} from "../../types/parent";

export const parentApi = createCrudService<Parent, ParentFormData>(
  endpoints.students.parents
);

export const studentParentApi = {
  async list(
    params?: QueryParams
  ): Promise<PaginatedResponse<StudentParentRelationship>> {
    return (
      await apiClient.get<PaginatedResponse<StudentParentRelationship>>(
        endpoints.students.studentParents,
        { params }
      )
    ).data;
  },

  async create(payload: {
    student_id: string;
    parent_id: string;
    relationship: string;
    is_primary: boolean;
    lives_with_student: boolean;
  }): Promise<StudentParentRelationship> {
    return (
      await apiClient.post<StudentParentRelationship>(
        endpoints.students.studentParents,
        payload
      )
    ).data;
  },

  async remove(id: number | string): Promise<void> {
    await apiClient.delete(
      `${endpoints.students.studentParents}${encodeURIComponent(String(id))}/`
    );
  },
};
