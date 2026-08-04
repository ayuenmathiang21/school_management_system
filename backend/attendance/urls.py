from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AttendanceSessionViewSet,
    AttendanceRecordViewSet,
    TeacherAttendanceViewSet,
    AttendanceSummaryViewSet,
)

router = DefaultRouter()

# ==========================================================
# Attendance Session
# ==========================================================

router.register(
    r"attendance-sessions",
    AttendanceSessionViewSet,
    basename="attendance-session",
)

# ==========================================================
# Student Attendance
# ==========================================================

router.register(
    r"attendance-records",
    AttendanceRecordViewSet,
    basename="attendance-record",
)

# ==========================================================
# Teacher Attendance
# ==========================================================

router.register(
    r"teacher-attendance",
    TeacherAttendanceViewSet,
    basename="teacher-attendance",
)

# ==========================================================
# Attendance Summary
# ==========================================================

router.register(
    r"attendance-summary",
    AttendanceSummaryViewSet,
    basename="attendance-summary",
)

urlpatterns = [
    path("", include(router.urls)),
]