/** Canonical endpoint paths verified against the Django URL/ViewSet layer. */
export const endpoints = {
  auth: {
    login: "login/",
    logout: "logout/",
    refresh: "token/refresh/",
    profile: "profile/",
    changePassword: "change-password/",
    preferences: "preferences/",
    passwordResetRequest: "password-reset/request/",
    passwordResetConfirm: "password-reset/confirm/",
    emailVerificationRequest: "email-verification/request/",
    emailVerificationConfirm: "email-verification/confirm/",
  },
  core: {
    users: "users/", roles: "roles/", permissions: "permissions/",
    userRoles: "user-roles/", rolePermissions: "role-permissions/",
    notifications: "notifications/", auditLogs: "audit-logs/",
    loginAttempts: "login-attempts/", userSessions: "user-sessions/",
    systemSettings: "system-settings/", fileAttachments: "file-attachments/",
    dashboard: "dashboard/", dashboardOverview: "dashboard/overview/",
    dashboardSummary: "dashboard/summary/", recentActivity: "dashboard/recent-activity/",
    systemHealth: "system-health/", schoolInformation: "school-information/",
    emailConfiguration: "email-configuration/", smsConfiguration: "sms-configuration/",
    securityConfiguration: "security-configuration/", backupConfiguration: "backup-configuration/",
    reports: {
      systemAnalytics: "reports/system-analytics/", userActivity: "reports/user-activity/",
      login: "reports/login-report/", sessions: "reports/session-report/",
      notifications: "reports/notification-report/", roles: "reports/role-distribution/",
    },
    charts: { dailyLogins: "charts/daily-logins/", notifications: "charts/notifications/", auditActions: "charts/audit-actions/" },
    exports: { users: "exports/users/", auditLogs: "exports/audit-logs/" },
    systemAdmin: "system-admin/", maintenance: "maintenance/", backup: "database/backup/",
    restore: "database/restore/", diagnostics: "system-diagnostics/", reset: "system-reset/",
  },
  students: {
    students: "students/", parents: "parents/", studentParents: "student-parents/",
    medicalRecords: "medical-records/", documents: "documents/", emergencyContacts: "emergency-contacts/",
    statusHistory: "status-history/",
  },
  teachers: {
    teachers: "teachers/", qualifications: "teacher-qualifications/", experiences: "teacher-experiences/",
    documents: "teacher-documents/", emergencyContacts: "teacher-emergency-contacts/", statusHistory: "teacher-status-history/",
  },
  academics: {
    departments: "departments/", academicYears: "academic-years/", terms: "terms/", classrooms: "classrooms/",
    classes: "classes/", sections: "sections/", subjectCategories: "subject-categories/", subjects: "subjects/",
    teacherSubjectAssignments: "teacher-subject-assignments/", classTeacherAssignments: "class-teacher-assignments/",
    studentEnrollments: "student-enrollments/", studentPromotions: "student-promotions/", timetables: "timetables/",
  },
  attendance: {
    sessions: "attendance-sessions/", records: "attendance-records/", teacher: "teacher-attendance/", summary: "attendance-summary/",
  },
  examinations: {
    types: "exam-types/", exams: "exams/", schedules: "exam-schedules/", grades: "grade-scales/",
    marks: "student-marks/", reportCards: "report-cards/", publications: "result-publications/", dashboard: "examination-dashboard/",
  },
  fees: {
    categories: "fee-categories/", paymentMethods: "payment-methods/", structures: "fee-structures/", discounts: "discounts/",
    scholarships: "scholarships/", waivers: "fee-waivers/", studentFees: "student-fees/", invoices: "invoices/",
    invoiceItems: "invoice-items/", payments: "payments/", receipts: "receipts/", fines: "fines/", balances: "student-balances/",
    administration: "financial-administration/",
  },
} as const;

export function detailPath(collection: string, id: number | string): string {
  return `${collection}${encodeURIComponent(String(id))}/`;
}

export function actionPath(collection: string, id: number | string, action: string): string {
  return `${detailPath(collection, id)}${action}/`;
}
