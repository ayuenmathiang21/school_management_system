export type Gender = "Male" | "Female";

export type BloodGroup =
  | "A+" | "A-" | "B+" | "B-" | "AB+" | "AB-" | "O+" | "O-";

export type StudentStatus =
  | "Registered" | "Active" | "Suspended" | "Transferred" | "Withdrawn" | "Graduated" | "Alumni";

export interface ParentSummary {
  parent_id: string;
  first_name: string;
  last_name: string;
  gender: Gender;
  relationship: "Father" | "Mother" | "Guardian";
  phone_number: string;
  alternative_phone?: string;
  email?: string | null;
  occupation?: string;
  employer?: string;
  national_id?: string;
  address?: string;
  emergency_contact?: boolean;
}

export interface StudentParentRelationship {
  id: number;
  student: string;
  parent: ParentSummary;
  relationship: ParentSummary["relationship"];
  is_primary: boolean;
  lives_with_student: boolean;
}

export interface MedicalRecord {
  student: string;
  blood_group?: BloodGroup | "";
  allergies?: string;
  chronic_conditions?: string;
  disabilities?: string;
  medications?: string;
  doctor_name?: string;
  doctor_phone?: string;
  emergency_notes?: string;
}

export interface StudentDocument {
  document_id: string;
  student: string;
  document_name: string;
  document_type: string;
  document_file: string;
  issue_date?: string | null;
  expiry_date?: string | null;
  uploaded_at?: string;
}

export interface EmergencyContact {
  contact_id: string;
  student: string;
  name: string;
  relationship?: string;
  phone_number?: string;
  alternative_phone?: string;
  email?: string | null;
  address?: string;
}

export interface StudentStatusHistory {
  id: number;
  student: string;
  status: StudentStatus;
  reason?: string;
  effective_date?: string | null;
  changed_by?: string | null;
  changed_by_name?: string | null;
}

export interface Student {
  student_id: string;
  admission_number: string;
  first_name: string;
  middle_name?: string;
  last_name: string;
  gender: Gender;
  date_of_birth?: string;
  place_of_birth?: string;
  nationality?: string;
  religion?: string;
  blood_group?: BloodGroup;
  email?: string | null;
  phone_number?: string;
  address?: string;
  city?: string;
  state?: string;
  country?: string;
  admission_date?: string;
  current_status: StudentStatus;
  photo?: string | null;
  created_at?: string;
  updated_at?: string;
}

export interface StudentDetail extends Student {
  parents: ParentSummary[];
  medical_record?: MedicalRecord | null;
  documents: StudentDocument[];
  emergency_contacts: EmergencyContact[];
  status_history: StudentStatusHistory[];
}

export interface StudentListParams {
  page?: number;
  page_size?: number;
  search?: string;
  status?: StudentStatus;
}

export interface StudentFormData {
  admission_number: string;
  first_name: string;
  middle_name?: string;
  last_name: string;
  gender: Gender;
  date_of_birth?: string;
  place_of_birth?: string;
  nationality?: string;
  religion?: string;
  blood_group?: BloodGroup;
  email?: string;
  phone_number?: string;
  address?: string;
  city?: string;
  state?: string;
  country?: string;
  admission_date?: string;
  photo?: File | null;
}

export type StudentUpdateData = Partial<StudentFormData> & {
  current_status?: StudentStatus;
};
