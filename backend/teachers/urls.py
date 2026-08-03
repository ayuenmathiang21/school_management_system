from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    TeacherViewSet,
    TeacherQualificationViewSet,
    TeacherExperienceViewSet,
    TeacherDocumentViewSet,
    TeacherEmergencyContactViewSet,
    TeacherStatusHistoryViewSet,
)

router = DefaultRouter()

# Teacher
router.register(
    r"teachers",
    TeacherViewSet,
    basename="teacher"
)

# Qualifications
router.register(
    r"teacher-qualifications",
    TeacherQualificationViewSet,
    basename="teacher-qualification"
)

# Experience
router.register(
    r"teacher-experiences",
    TeacherExperienceViewSet,
    basename="teacher-experience"
)

# Documents
router.register(
    r"teacher-documents",
    TeacherDocumentViewSet,
    basename="teacher-document"
)

# Emergency Contacts
router.register(
    r"teacher-emergency-contacts",
    TeacherEmergencyContactViewSet,
    basename="teacher-emergency-contact"
)

# Status History
router.register(
    r"teacher-status-history",
    TeacherStatusHistoryViewSet,
    basename="teacher-status-history"
)

urlpatterns = [
    path("", include(router.urls)),
]