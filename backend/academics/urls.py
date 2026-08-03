from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    DepartmentViewSet,
    AcademicYearViewSet,
    TermViewSet,
    ClassroomViewSet,
    SchoolClassViewSet,
    SectionViewSet,
    SubjectCategoryViewSet,
    SubjectViewSet,
    TeacherSubjectAssignmentViewSet,
    ClassTeacherAssignmentViewSet,
    StudentEnrollmentViewSet,
    StudentPromotionViewSet,
    TimetableViewSet,
)

router = DefaultRouter()

# ==========================================================
# Foundation
# ==========================================================

router.register(
    r"departments",
    DepartmentViewSet,
    basename="department",
)

router.register(
    r"academic-years",
    AcademicYearViewSet,
    basename="academic-year",
)

router.register(
    r"terms",
    TermViewSet,
    basename="term",
)

router.register(
    r"classrooms",
    ClassroomViewSet,
    basename="classroom",
)

router.register(
    r"classes",
    SchoolClassViewSet,
    basename="school-class",
)

router.register(
    r"sections",
    SectionViewSet,
    basename="section",
)

router.register(
    r"subject-categories",
    SubjectCategoryViewSet,
    basename="subject-category",
)

router.register(
    r"subjects",
    SubjectViewSet,
    basename="subject",
)

# ==========================================================
# Academic Operations
# ==========================================================

router.register(
    r"teacher-subject-assignments",
    TeacherSubjectAssignmentViewSet,
    basename="teacher-subject-assignment",
)

router.register(
    r"class-teacher-assignments",
    ClassTeacherAssignmentViewSet,
    basename="class-teacher-assignment",
)

router.register(
    r"student-enrollments",
    StudentEnrollmentViewSet,
    basename="student-enrollment",
)

router.register(
    r"student-promotions",
    StudentPromotionViewSet,
    basename="student-promotion",
)

router.register(
    r"timetables",
    TimetableViewSet,
    basename="timetable",
)

urlpatterns = [
    path("", include(router.urls)),
]