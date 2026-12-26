export type TeacherGender = "Male" | "Female";
export type EmploymentType = "Full Time" | "Part Time" | "Contract";
export type TeacherStatus = "Recruited" | "Active" | "On Leave" | "Suspended" | "Resigned" | "Retired" | "Terminated";

export interface Teacher {
  teacher_id: string;
  employee_number: string;
  first_name: string;
  middle_name?: string;
  last_name: string;
  gender: TeacherGender;
  date_of_birth: string;
  nationality?: string;
  national_id?: string;
  phone_number: string;
  alternative_phone?: string;
  email: string;
  address?: string;
  city?: string;
  state?: string;
  country?: string;
  photo?: string | null;
  employment_date: string;
  employment_type: EmploymentType;
  designation: string;
  department: string;
  salary: string | number;
  status: TeacherStatus;
  created_at?: string;
  updated_at?: string;
}

export interface TeacherDetail extends Teacher {
  qualifications: TeacherQualification[];
  experiences: TeacherExperience[];
  documents: TeacherDocument[];
  emergency_contacts: TeacherEmergencyContact[];
  status_history: TeacherStatusHistory[];
}

export interface TeacherQualification { qualification_id: string; teacher: string; qualification: string; institution: string; specialization?: string; graduation_year: number; certificate_file?: string | null; }
export interface TeacherExperience { experience_id: string; teacher: string; employer: string; position: string; start_date: string; end_date?: string | null; responsibilities?: string; }
export type TeacherDocumentType = "Employment Contract" | "Degree Certificate" | "Academic Transcript" | "Teaching License" | "Curriculum Vitae" | "Passport" | "National ID" | "Police Clearance" | "Other";
export interface TeacherDocument { document_id: string; teacher: string; document_name: string; document_type: TeacherDocumentType; file: string; uploaded_at?: string; }
export interface TeacherEmergencyContact { contact_id: string; teacher: string; full_name: string; relationship: string; phone_number: string; email?: string | null; address?: string; }
export interface TeacherStatusHistory { history_id: string; teacher: string; status: TeacherStatus; reason?: string; effective_date: string; changed_by?: number | null; changed_by_name?: string | null; created_at?: string; }

export interface TeacherFormData {
  employee_number: string; first_name: string; middle_name: string; last_name: string; gender: TeacherGender;
  date_of_birth: string; nationality: string; national_id: string; phone_number: string; alternative_phone: string;
  email: string; address: string; city: string; state: string; country: string; photo: File | null;
  employment_date: string; employment_type: EmploymentType; designation: string; department: string; salary: string; status: TeacherStatus;
}
