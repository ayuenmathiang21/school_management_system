
import type { AcademicCrudConfig } from "./AcademicCrudPage";

export const academicConfigs: Record<string, AcademicCrudConfig> = {
  // --------------------------------------------------
  // DEPARTMENTS
  // --------------------------------------------------
  departments: {
    title: "Departments",
    description: "Manage academic departments.",
    endpoint: "departments/",
    searchPlaceholder: "Search department name or code...",
    fields: [
      { key: "department_name", label: "Department name", required: true },
      { key: "department_code", label: "Department code", required: true },
      { key: "description", label: "Description", type: "textarea" },
    ],
  },

  // --------------------------------------------------
  // ACADEMIC YEARS
  // --------------------------------------------------
  academicYears: {
    title: "Academic Years",
    description: "Manage academic years and select the current year.",
    endpoint: "academic-years/",
    action: "current-year",
    fields: [
      { key: "year_name", label: "Year name", required: true },
      { key: "start_date", label: "Start date", type: "date", required: true },
      { key: "end_date", label: "End date", type: "date", required: true },
      { key: "is_current", label: "Current year", type: "boolean" },
    ],
  },

  // --------------------------------------------------
  // TERMS
  // --------------------------------------------------
  terms: {
    title: "Terms",
    description: "Manage academic terms.",
    endpoint: "terms/",
    filterKey: "academic_year",
    filterLabel: "Academic year",
    fields: [
      {
        key: "academic_year",
        label: "Academic year",
        type: "select",
        optionsEndpoint: "academic-years/",
        optionValue: "academic_year_id",
        optionLabel: "year_name",
        required: true,
      },
      {
        key: "name",
        label: "Term",
        type: "select",
        options: ["Term One", "Term Two", "Term Three"],
        required: true,
      },
      { key: "start_date", label: "Start date", type: "date", required: true },
      { key: "end_date", label: "End date", type: "date", required: true },
    ],
  },

  // --------------------------------------------------
  // CLASSROOMS
  // --------------------------------------------------
  classrooms: {
    title: "Classrooms",
    description: "Manage classrooms and learning spaces.",
    endpoint: "classrooms/",
    searchPlaceholder: "Search room number or building...",
    filterKey: "building",
    filterLabel: "Building",
    fields: [
      { key: "room_number", label: "Room number", required: true },
      { key: "building", label: "Building" },
      { key: "capacity", label: "Capacity", type: "number", required: true },
      { key: "description", label: "Description", type: "textarea" },
    ],
  },

  // --------------------------------------------------
  // SCHOOL CLASSES
  // --------------------------------------------------
  classes: {
    title: "Classes",
    description: "Manage school classes.",
    endpoint: "classes/",
    searchPlaceholder: "Search class name or code...",
    filterKey: "department",
    filterLabel: "Department",
    fields: [
      { key: "class_name", label: "Class name", required: true },
      { key: "class_code", label: "Class code", required: true },
      {
        key: "department",
        label: "Department",
        type: "select",
        optionsEndpoint: "departments/",
        optionValue: "department_id",
        optionLabel: "department_name",
        required: true,
      },
      { key: "description", label: "Description", type: "textarea" },
    ],
  },

  // --------------------------------------------------
  // SECTIONS
  // --------------------------------------------------
  sections: {
    title: "Sections",
    description: "Manage class sections.",
    endpoint: "sections/",
    searchPlaceholder: "Search section...",
    fields: [
      { key: "section_name", label: "Section name", required: true },
      {
        key: "school_class",
        label: "School class",
        type: "select",
        optionsEndpoint: "classes/",
        optionValue: "class_id",
        optionLabel: "class_name",
        required: true,
      },
      {
        key: "classroom",
        label: "Classroom",
        type: "select",
        optionsEndpoint: "classrooms/",
        optionValue: "classroom_id",
        optionLabel: "room_number",
      },
      { key: "capacity", label: "Capacity", type: "number" },
    ],
  },

  // --------------------------------------------------
  // SUBJECT CATEGORIES
  // --------------------------------------------------
  subjectCategories: {
    title: "Subject Categories",
    description: "Manage subject categories.",
    endpoint: "subject-categories/",
    fields: [
      { key: "category_name", label: "Category name", required: true },
      { key: "description", label: "Description", type: "textarea" },
    ],
  },

  // --------------------------------------------------
  // SUBJECTS
  // --------------------------------------------------
  subjects: {
    title: "Subjects",
    description: "Manage school subjects.",
    endpoint: "subjects/",
    searchPlaceholder: "Search subject...",
    fields: [
      { key: "subject_name", label: "Subject name", required: true },
      { key: "subject_code", label: "Subject code", required: true },
      {
        key: "department",
        label: "Department",
        type: "select",
        optionsEndpoint: "departments/",
        optionValue: "department_id",
        optionLabel: "department_name",
        required: true,
      },
      {
        key: "category",
        label: "Subject category",
        type: "select",
        optionsEndpoint: "subject-categories/",
        optionValue: "category_id",
        optionLabel: "category_name",
      },
    ],
  },

  // --------------------------------------------------
  // TEACHER SUBJECT ASSIGNMENTS
  // --------------------------------------------------
  teacherSubjectAssignments: {
    title: "Teacher Subject Assignments",
    description: "Assign teachers to subjects, classes and sections.",
    endpoint: "teacher-subject-assignments/",
    fields: [
      {
        key: "teacher",
        label: "Teacher",
        type: "select",
        optionsEndpoint: "teachers/",
        optionValue: "teacher_id",
        optionLabel: "first_name",
        required: true,
      },
      {
        key: "subject",
        label: "Subject",
        type: "select",
        optionsEndpoint: "subjects/",
        optionValue: "subject_id",
        optionLabel: "subject_name",
        required: true,
      },
      {
        key: "school_class",
        label: "Class",
        type: "select",
        optionsEndpoint: "classes/",
        optionValue: "class_id",
        optionLabel: "class_name",
        required: true,
      },
      {
        key: "section",
        label: "Section",
        type: "select",
        optionsEndpoint: "sections/",
        optionValue: "section_id",
        optionLabel: "section_name",
        required: true,
      },
      {
        key: "academic_year",
        label: "Academic year",
        type: "select",
        optionsEndpoint: "academic-years/",
        optionValue: "academic_year_id",
        optionLabel: "year_name",
        required: true,
      },
      {
        key: "term",
        label: "Term",
        type: "select",
        optionsEndpoint: "terms/",
        optionValue: "term_id",
        optionLabel: "name",
        required: true,
      },
      { key: "assigned_date", label: "Assigned date", type: "date", required: true },
    ],
  },

  // --------------------------------------------------
  // CLASS TEACHER ASSIGNMENTS
  // --------------------------------------------------
  classTeacherAssignments: {
    title: "Class Teacher Assignments",
    description: "Assign class teachers to classes and sections.",
    endpoint: "class-teacher-assignments/",
    fields: [
      {
        key: "teacher",
        label: "Teacher",
        type: "select",
        optionsEndpoint: "teachers/",
        optionValue: "teacher_id",
        optionLabel: "first_name",
        required: true,
      },
      {
        key: "school_class",
        label: "Class",
        type: "select",
        optionsEndpoint: "classes/",
        optionValue: "class_id",
        optionLabel: "class_name",
        required: true,
      },
      {
        key: "section",
        label: "Section",
        type: "select",
        optionsEndpoint: "sections/",
        optionValue: "section_id",
        optionLabel: "section_name",
        required: true,
      },
      {
        key: "academic_year",
        label: "Academic year",
        type: "select",
        optionsEndpoint: "academic-years/",
        optionValue: "academic_year_id",
        optionLabel: "year_name",
        required: true,
      },
      {
        key: "term",
        label: "Term",
        type: "select",
        optionsEndpoint: "terms/",
        optionValue: "term_id",
        optionLabel: "name",
        required: true,
      },
      { key: "assigned_date", label: "Assigned date", type: "date", required: true },
    ],
  },

  // --------------------------------------------------
  // STUDENT ENROLLMENTS
  // --------------------------------------------------
  studentEnrollments: {
    title: "Student Enrollments",
    description: "Manage student enrollment records.",
    endpoint: "student-enrollments/",
    filterKey: "student",
    filterLabel: "Student",
    fields: [
      {
        key: "student",
        label: "Student",
        type: "select",
        optionsEndpoint: "students/",
        optionValue: "student_id",
        optionLabel: "first_name",
        required: true,
      },
      {
        key: "school_class",
        label: "Class",
        type: "select",
        optionsEndpoint: "classes/",
        optionValue: "class_id",
        optionLabel: "class_name",
        required: true,
      },
      {
        key: "section",
        label: "Section",
        type: "select",
        optionsEndpoint: "sections/",
        optionValue: "section_id",
        optionLabel: "section_name",
        required: true,
      },
      {
        key: "academic_year",
        label: "Academic year",
        type: "select",
        optionsEndpoint: "academic-years/",
        optionValue: "academic_year_id",
        optionLabel: "year_name",
        required: true,
      },
      { key: "enrollment_date", label: "Enrollment date", type: "date", required: true },
      {
        key: "status",
        label: "Status",
        type: "select",
        options: ["Enrolled", "Promoted", "Transferred", "Withdrawn", "Graduated"],
      },
    ],
  },

  // --------------------------------------------------
  // STUDENT PROMOTIONS
  // --------------------------------------------------
  studentPromotions: {
    title: "Student Promotions",
    description: "Manage promotion records and apply approved promotions.",
    endpoint: "student-promotions/",
    filterKey: "student",
    filterLabel: "Student",
    action: "apply-promotion",
    fields: [
      {
        key: "student",
        label: "Student",
        type: "select",
        optionsEndpoint: "students/",
        optionValue: "student_id",
        optionLabel: "first_name",
        required: true,
      },
      {
        key: "from_class",
        label: "From class",
        type: "select",
        optionsEndpoint: "classes/",
        optionValue: "class_id",
        optionLabel: "class_name",
        required: true,
      },
      {
        key: "to_class",
        label: "To class",
        type: "select",
        optionsEndpoint: "classes/",
        optionValue: "class_id",
        optionLabel: "class_name",
        required: true,
      },
      {
        key: "academic_year",
        label: "Academic year",
        type: "select",
        optionsEndpoint: "academic-years/",
        optionValue: "academic_year_id",
        optionLabel: "year_name",
        required: true,
      },
      { key: "promoted_date", label: "Promotion date", type: "date", required: true },
      { key: "remarks", label: "Remarks", type: "textarea" },
    ],
  },

  // --------------------------------------------------
  // TIMETABLES
  // --------------------------------------------------
  timetables: {
    title: "Timetables",
    description: "Manage timetable entries and scheduling.",
    endpoint: "timetables/",
    filterKey: "weekday",
    filterLabel: "Weekday",
    fields: [
      {
        key: "school_class",
        label: "Class",
        type: "select",
        optionsEndpoint: "classes/",
        optionValue: "class_id",
        optionLabel: "class_name",
        required: true,
      },
      {
        key: "section",
        label: "Section",
        type: "select",
        optionsEndpoint: "sections/",
        optionValue: "section_id",
        optionLabel: "section_name",
        required: true,
      },
      {
        key: "subject",
        label: "Subject",
        type: "select",
        optionsEndpoint: "subjects/",
        optionValue: "subject_id",
        optionLabel: "subject_name",
        required: true,
      },
      {
        key: "teacher",
        label: "Teacher",
        type: "select",
        optionsEndpoint: "teachers/",
        optionValue: "teacher_id",
        optionLabel: "first_name",
        required: true,
      },
      {
        key: "classroom",
        label: "Classroom",
        type: "select",
        optionsEndpoint: "classrooms/",
        optionValue: "classroom_id",
        optionLabel: "room_number",
      },
      {
        key: "academic_year",
        label: "Academic year",
        type: "select",
        optionsEndpoint: "academic-years/",
        optionValue: "academic_year_id",
        optionLabel: "year_name",
        required: true,
      },
      {
        key: "term",
        label: "Term",
        type: "select",
        optionsEndpoint: "terms/",
        optionValue: "term_id",
        optionLabel: "name",
        required: true,
      },
      {
        key: "weekday",
        label: "Weekday",
        type: "select",
        options: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
        required: true,
      },
      { key: "start_time", label: "Start time", type: "time", required: true },
      { key: "end_time", label: "End time", type: "time", required: true },
    ],
  },
};
