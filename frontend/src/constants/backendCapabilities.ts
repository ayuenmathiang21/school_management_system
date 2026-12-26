/**
 * Frontend capability registry. Every endpoint here exists in the Django
 * backend shipped with this project. Do not add speculative endpoints.
 */
export const BACKEND_CAPABILITIES = {
  students: ["students/", "parents/", "student-parents/", "medical-records/", "documents/", "emergency-contacts/", "status-history/"],
  teachers: ["teachers/", "teacher-qualifications/", "teacher-experiences/", "teacher-documents/", "teacher-emergency-contacts/", "teacher-status-history/"],
  academics: ["departments/", "academic-years/", "terms/", "classrooms/", "classes/", "sections/", "subject-categories/", "subjects/", "teacher-subject-assignments/", "class-teacher-assignments/", "student-enrollments/", "student-promotions/", "timetables/"],
  attendance: ["attendance-sessions/", "attendance-records/", "teacher-attendance/", "attendance-summary/"],
  examinations: ["exam-types/", "exams/", "exam-schedules/", "grade-scales/", "student-marks/", "report-cards/", "result-publications/", "examination-dashboard/"],
  fees: ["fee-categories/", "payment-methods/", "fee-structures/", "discounts/", "scholarships/", "fee-waivers/", "student-fees/", "invoices/", "invoice-items/", "payments/", "receipts/", "fines/", "student-balances/", "financial-administration/"],
  core: ["users/", "roles/", "permissions/", "user-roles/", "role-permissions/", "notifications/", "audit-logs/", "login-attempts/", "user-sessions/", "system-settings/", "file-attachments/"],
  reports: ["reports/system-analytics/", "reports/user-activity/", "reports/login-report/", "reports/session-report/", "reports/notification-report/", "reports/role-distribution/", "charts/daily-logins/", "charts/notifications/", "charts/audit-actions/"],
} as const;
