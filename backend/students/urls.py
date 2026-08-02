from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    StudentViewSet,
    ParentViewSet,
    StudentParentViewSet,
    StudentMedicalRecordViewSet,
    StudentDocumentViewSet,
    EmergencyContactViewSet,
    StudentStatusHistoryViewSet,
)

router = DefaultRouter()

router.register(r"students", StudentViewSet, basename="student")
router.register(r"parents", ParentViewSet, basename="parent")
router.register(r"student-parents", StudentParentViewSet, basename="student-parent")
router.register(r"medical-records", StudentMedicalRecordViewSet, basename="medical-record")
router.register(r"documents", StudentDocumentViewSet, basename="document")
router.register(r"emergency-contacts", EmergencyContactViewSet, basename="emergency-contact")
router.register(r"status-history", StudentStatusHistoryViewSet, basename="status-history")

urlpatterns = [
    path("", include(router.urls)),
]