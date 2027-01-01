import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { lazy, Suspense } from "react";
import ProtectedRoute from "./ProtectedRoute";
import PermissionRoute from "./PermissionRoute";
const Login = lazy(() => import("../pages/Login"));
const Dashboard = lazy(() => import("../pages/Dashboard"));
const Forbidden = lazy(() => import("../pages/Forbidden"));
const ForgotPassword = lazy(() => import("../pages/ForgotPassword"));
const ResetPassword = lazy(() => import("../pages/ResetPassword"));
const VerifyEmail = lazy(() => import("../pages/VerifyEmail"));
const StudentsPage = lazy(() => import("../pages/students/StudentsPage"));
const StudentCreatePage = lazy(() => import("../pages/students/StudentCreatePage"));
const StudentDetailPage = lazy(() => import("../pages/students/StudentDetailPage"));
const StudentEditPage = lazy(() => import("../pages/students/StudentEditPage"));
import DashboardLayout from "../layouts/DashboardLayout";
import AuthLayout from "../layouts/AuthLayout";
import { PERMISSIONS } from "../constants/permissions";
const ParentsPage = lazy(  () => import("../features/parents/pages/ParentsPage"));
const ParentDetailPage = lazy(() => import("../features/parents/pages/ParentDetailPage"));
const ParentFormPage = lazy(() => import("../features/parents/pages/ParentFormPage"));
const TeachersPage = lazy(() => import("../features/teachers/pages/TeachersPage"));
const TeacherFormPage = lazy(() => import("../features/teachers/pages/TeacherFormPage"));
const TeacherDetailPage = lazy(() => import("../features/teachers/pages/TeacherDetailPage"));
const DepartmentsPage = lazy(() => import("../features/academics/pages/DepartmentsPage"));
const AcademicYearsPage = lazy(() => import("../features/academics/pages/AcademicYearsPage"));
const TermsPage = lazy(() => import("../features/academics/pages/TermsPage"));
const ClassroomsPage = lazy(() => import("../features/academics/pages/ClassroomsPage"));
const ClassesPage = lazy(() => import("../features/academics/pages/ClassesPage"));
const SectionsPage = lazy(() => import("../features/academics/pages/SectionsPage"));
const SubjectCategoriesPage = lazy(() => import("../features/academics/pages/SubjectCategoriesPage"));
const SubjectsPage = lazy(() => import("../features/academics/pages/SubjectsPage"));
const TeacherSubjectAssignmentsPage = lazy(() => import("../features/academics/pages/TeacherSubjectAssignmentsPage"));
const ClassTeacherAssignmentsPage = lazy(() => import("../features/academics/pages/ClassTeacherAssignmentsPage"));
const StudentEnrollmentsPage = lazy(() => import("../features/academics/pages/StudentEnrollmentsPage"));
const StudentPromotionsPage = lazy(() => import("../features/academics/pages/StudentPromotionsPage"));
const TimetablesPage = lazy(() => import("../features/academics/pages/TimetablesPage"));
const AttendanceSessionsPage = lazy(() => import("../features/attendance/pages/AttendanceSessionsPage"));
const AttendanceRecordsPage = lazy(() => import("../features/attendance/pages/AttendanceRecordsPage"));
const TeacherAttendancePage = lazy(() => import("../features/attendance/pages/TeacherAttendancePage"));
const AttendanceSummaryPage = lazy(() => import("../features/attendance/pages/AttendanceSummaryPage"));
const ExamTypesPage = lazy(() => import("../features/examinations/pages/ExamTypesPage"));
const ExamsPage = lazy(() => import("../features/examinations/pages/ExamsPage"));
const ExamSchedulesPage = lazy(() => import("../features/examinations/pages/ExamSchedulesPage"));
const GradeScalesPage = lazy(() => import("../features/examinations/pages/GradeScalesPage"));
const StudentMarksPage = lazy(() => import("../features/examinations/pages/StudentMarksPage"));
const ReportCardsPage = lazy(() => import("../features/examinations/pages/ReportCardsPage"));
const ResultPublicationsPage = lazy(() => import("../features/examinations/pages/ResultPublicationsPage"));
const ExaminationDashboardPage = lazy(() => import("../features/examinations/pages/ExaminationDashboardPage"));
const FeeCategoriesPage = lazy(() => import("../features/fees/pages/FeeCategoriesPage"));
const PaymentMethodsPage = lazy(() => import("../features/fees/pages/PaymentMethodsPage"));
const FeeStructuresPage = lazy(() => import("../features/fees/pages/FeeStructuresPage"));
const DiscountsPage = lazy(() => import("../features/fees/pages/DiscountsPage"));
const ScholarshipsPage = lazy(() => import("../features/fees/pages/ScholarshipsPage"));
const FeeWaiversPage = lazy(() => import("../features/fees/pages/FeeWaiversPage"));
const StudentFeesPage = lazy(() => import("../features/fees/pages/StudentFeesPage"));
const InvoicesPage = lazy(() => import("../features/fees/pages/InvoicesPage"));
const InvoiceItemsPage = lazy(() => import("../features/fees/pages/InvoiceItemsPage"));
const PaymentsPage = lazy(() => import("../features/fees/pages/PaymentsPage"));
const ReceiptsPage = lazy(() => import("../features/fees/pages/ReceiptsPage"));
const FinesPage = lazy(() => import("../features/fees/pages/FinesPage"));
const StudentBalancesPage = lazy(() => import("../features/fees/pages/StudentBalancesPage"));
const FinancialAdministrationPage = lazy(() => import("../features/fees/pages/FinancialAdministrationPage"));
const NotificationsPage = lazy(() => import("../pages/NotificationsPage"));
const UsersPage = lazy(() => import("../features/users/pages/UsersPage"));
const SettingsPage = lazy(() => import("../features/settings/pages/SettingsPage"));
const ReportsPage = lazy(() => import("../features/reports/ReportsDashboardPage"));
const Profile = lazy(() => import("../pages/Profile"));
const ChangePassword = lazy(() => import("../pages/ChangePassword"));

export default function AppRoutes() {
  return <BrowserRouter><Suspense fallback={<div className="route-loading" role="status" aria-live="polite">Loading page…</div>}><Routes>
    <Route element={<AuthLayout />}>
      <Route path="/login" element={<Login />} />
      <Route path="/forgot-password" element={<ForgotPassword />} />
      <Route path="/reset-password" element={<ResetPassword />} />
    </Route>
    <Route path="/verify-email" element={<VerifyEmail />} />
    <Route path="/forbidden" element={<Forbidden />} />
    <Route element={<ProtectedRoute />}>
      <Route element={<DashboardLayout />}>
        <Route path="/dashboard" element={<Dashboard />} />
        <Route element={<PermissionRoute permissions={[PERMISSIONS.STUDENTS]} />}>
          <Route path="/students" element={<StudentsPage />} />
          <Route path="/students/create" element={<StudentCreatePage />} />
          <Route path="/students/:studentId" element={<StudentDetailPage />} />
          <Route path="/students/:studentId/edit" element={<StudentEditPage />} />
        </Route>
        <Route element={<PermissionRoute permissions={[PERMISSIONS.STUDENTS]} />}>
          <Route path="/parents" element={<ParentsPage />} />
          <Route path="/parents/new" element={<ParentFormPage />} />
          <Route path="/parents/:parentId" element={<ParentDetailPage />} />
          <Route path="/parents/:parentId/edit" element={<ParentFormPage />} />
        </Route>
        <Route element={<PermissionRoute permissions={[PERMISSIONS.TEACHERS]} />}><Route path="/teachers" element={<TeachersPage />} /><Route path="/teachers/new" element={<TeacherFormPage />} /><Route path="/teachers/:teacherId" element={<TeacherDetailPage />} /><Route path="/teachers/:teacherId/edit" element={<TeacherFormPage />} /></Route>
        <Route element={<PermissionRoute permissions={[PERMISSIONS.ACADEMICS]} />}>
          <Route path="/academics/departments" element={<DepartmentsPage />} />
          <Route path="/academics/years" element={<AcademicYearsPage />} />
          <Route path="/academics/terms" element={<TermsPage />} />
          <Route path="/academics/classrooms" element={<ClassroomsPage />} />
          <Route path="/academics/classes" element={<ClassesPage />} />
          <Route path="/academics/sections" element={<SectionsPage />} />
          <Route path="/academics/subject-categories" element={<SubjectCategoriesPage />} />
          <Route path="/academics/subjects" element={<SubjectsPage />} />
          <Route path="/academics/teacher-subject-assignments" element={<TeacherSubjectAssignmentsPage />} />
          <Route path="/academics/class-teacher-assignments" element={<ClassTeacherAssignmentsPage />} />
          <Route path="/academics/enrollments" element={<StudentEnrollmentsPage />} />
          <Route path="/academics/promotions" element={<StudentPromotionsPage />} />
          <Route path="/academics/timetables" element={<TimetablesPage />} />
        </Route>
        <Route element={<PermissionRoute permissions={[PERMISSIONS.ATTENDANCE]} />}>
          <Route path="/attendance/sessions" element={<AttendanceSessionsPage />} />
          <Route path="/attendance/records" element={<AttendanceRecordsPage />} />
          <Route path="/attendance/teacher" element={<TeacherAttendancePage />} />
          <Route path="/attendance/summary" element={<AttendanceSummaryPage />} />
        </Route>
        <Route element={<PermissionRoute permissions={[PERMISSIONS.EXAMINATIONS]} />}>
          <Route path="/examinations/dashboard" element={<ExaminationDashboardPage />} />
          <Route path="/examinations/types" element={<ExamTypesPage />} />
          <Route path="/examinations" element={<ExamsPage />} />
          <Route path="/examinations/schedules" element={<ExamSchedulesPage />} />
          <Route path="/examinations/grade-scales" element={<GradeScalesPage />} />
          <Route path="/examinations/marks" element={<StudentMarksPage />} />
          <Route path="/examinations/report-cards" element={<ReportCardsPage />} />
          <Route path="/examinations/publications" element={<ResultPublicationsPage />} />
        </Route>
        <Route element={<PermissionRoute permissions={[PERMISSIONS.FEES]} />}>
          <Route path="/fees/financial-administration" element={<FinancialAdministrationPage />} />
          <Route path="/fees/categories" element={<FeeCategoriesPage />} />
          <Route path="/fees/payment-methods" element={<PaymentMethodsPage />} />
          <Route path="/fees/structures" element={<FeeStructuresPage />} />
          <Route path="/fees/discounts" element={<DiscountsPage />} />
          <Route path="/fees/scholarships" element={<ScholarshipsPage />} />
          <Route path="/fees/waivers" element={<FeeWaiversPage />} />
          <Route path="/fees/student-fees" element={<StudentFeesPage />} />
          <Route path="/fees/invoices" element={<InvoicesPage />} />
          <Route path="/fees/invoice-items" element={<InvoiceItemsPage />} />
          <Route path="/fees/payments" element={<PaymentsPage />} />
          <Route path="/fees/receipts" element={<ReceiptsPage />} />
          <Route path="/fees/fines" element={<FinesPage />} />
          <Route path="/fees/balances" element={<StudentBalancesPage />} />
        </Route>
        <Route element={<PermissionRoute permissions={[PERMISSIONS.REPORTS]} />}>
          <Route path="/reports" element={<ReportsPage />} />
        </Route>
        <Route path="/notifications" element={<NotificationsPage />} />
        <Route path="/profile" element={<Profile />} />
        <Route path="/change-password" element={<ChangePassword />} />
        <Route element={<PermissionRoute permissions={[PERMISSIONS.USERS]} />}>
          <Route path="/users" element={<UsersPage />} />
          <Route path="/users/roles" element={<UsersPage resource="roles" />} />
          <Route path="/users/permissions" element={<UsersPage resource="permissions" />} />
          <Route path="/users/user-roles" element={<UsersPage resource="user-roles" />} />
          <Route path="/users/role-permissions" element={<UsersPage resource="role-permissions" />} />
          <Route path="/users/user-sessions" element={<UsersPage resource="user-sessions" />} />
          <Route path="/users/login-attempts" element={<UsersPage resource="login-attempts" />} />
          <Route path="/users/audit-logs" element={<UsersPage resource="audit-logs" />} />
        </Route>
        <Route element={<PermissionRoute adminOnly />}>
          <Route path="/settings" element={<SettingsPage />} />
        </Route>
      </Route>
    </Route>
    <Route path="/" element={<Navigate to="/dashboard" replace />} />
    <Route path="*" element={<Navigate to="/dashboard" replace />} />
  </Routes></Suspense></BrowserRouter>;
}
