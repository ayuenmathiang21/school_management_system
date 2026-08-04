from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ExamTypeViewSet,
    ExamViewSet,
    ExamScheduleViewSet,
    GradeScaleViewSet,
    StudentMarkViewSet,
    ReportCardViewSet,
    ResultPublicationViewSet,
    ExaminationDashboardViewSet,
)

router = DefaultRouter()

# ==========================================================
# Examination Setup
# ==========================================================

router.register(
    r"exam-types",
    ExamTypeViewSet,
    basename="exam-type",
)

router.register(
    r"exams",
    ExamViewSet,
    basename="exam",
)

router.register(
    r"exam-schedules",
    ExamScheduleViewSet,
    basename="exam-schedule",
)

# ==========================================================
# Grading
# ==========================================================

router.register(
    r"grade-scales",
    GradeScaleViewSet,
    basename="grade-scale",
)

# ==========================================================
# Student Results
# ==========================================================

router.register(
    r"student-marks",
    StudentMarkViewSet,
    basename="student-mark",
)

router.register(
    r"report-cards",
    ReportCardViewSet,
    basename="report-card",
)

# ==========================================================
# Result Publication
# ==========================================================

router.register(
    r"result-publications",
    ResultPublicationViewSet,
    basename="result-publication",
)

# ==========================================================
# Dashboard
# ==========================================================

router.register(
    r"examination-dashboard",
    ExaminationDashboardViewSet,
    basename="examination-dashboard",
)

urlpatterns = [
    path("", include(router.urls)),
]