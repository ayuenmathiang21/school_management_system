import type { Gender, Student } from "./student";

export type ParentRelationship = "Father" | "Mother" | "Guardian";

export interface Parent {
  parent_id: string;
  user?: number | string | null;
  first_name: string;
  last_name: string;
  gender: Gender;
  relationship: ParentRelationship;
  phone_number: string;
  alternative_phone?: string;
  email?: string | null;
  occupation?: string;
  employer?: string;
  national_id?: string;
  address?: string;
  emergency_contact: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface ParentFormData {
  first_name: string;
  last_name: string;
  gender: Gender;
  relationship: ParentRelationship;
  phone_number: string;
  alternative_phone: string;
  email: string;
  occupation: string;
  employer: string;
  national_id: string;
  address: string;
  emergency_contact: boolean;
}

export interface StudentParentRelationship {
  id: number;
  student: string;
  parent: Parent;
  relationship: ParentRelationship;
  is_primary: boolean;
  lives_with_student: boolean;
}

export interface ParentStudent extends Student {
  relationship?: ParentRelationship;
  is_primary?: boolean;
  lives_with_student?: boolean;
}
