from django.db.models import Q

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from .models import (
    Teacher,
    TeacherQualification,
    TeacherExperience,
    TeacherDocument,
    TeacherEmergencyContact,
    TeacherStatusHistory,
)

from .serializers import (
    TeacherSerializer,
    TeacherListSerializer,
    TeacherDetailSerializer,
    TeacherQualificationSerializer,
    TeacherExperienceSerializer,
    TeacherDocumentSerializer,
    TeacherEmergencyContactSerializer,
    TeacherStatusHistorySerializer,
)


# ==========================================================
# Teacher ViewSet
# ==========================================================

class TeacherViewSet(viewsets.ModelViewSet):

    queryset = Teacher.objects.all().order_by("employee_number")

    parser_classes = [MultiPartParser, FormParser]

    def get_serializer_class(self):

        if self.action == "list":
            return TeacherListSerializer

        if self.action == "retrieve":
            return TeacherDetailSerializer

        return TeacherSerializer

    def get_queryset(self):

        queryset = Teacher.objects.all()

        search = self.request.query_params.get("search")
        status_filter = self.request.query_params.get("status")
        department = self.request.query_params.get("department")

        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(employee_number__icontains=search)
                | Q(email__icontains=search)
            )

        if status_filter:
            queryset = queryset.filter(status=status_filter)

        if department:
            queryset = queryset.filter(
                department__icontains=department
            )

        return queryset.order_by("employee_number")

    # -----------------------------------------------------
    # Activate Teacher
    # -----------------------------------------------------

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):

        teacher = self.get_object()

        teacher.status = Teacher.Status.ACTIVE
        teacher.save()

        TeacherStatusHistory.objects.create(
            teacher=teacher,
            status=Teacher.Status.ACTIVE,
            reason="Teacher activated",
            effective_date=request.data.get("effective_date"),
            changed_by=request.user,
        )

        return Response(
            {"message": "Teacher activated successfully."},
            status=status.HTTP_200_OK,
        )

    # -----------------------------------------------------
    # Suspend Teacher
    # -----------------------------------------------------

    @action(detail=True, methods=["post"])
    def suspend(self, request, pk=None):

        teacher = self.get_object()

        teacher.status = Teacher.Status.SUSPENDED
        teacher.save()

        TeacherStatusHistory.objects.create(
            teacher=teacher,
            status=Teacher.Status.SUSPENDED,
            reason=request.data.get("reason", ""),
            effective_date=request.data.get("effective_date"),
            changed_by=request.user,
        )

        return Response(
            {"message": "Teacher suspended successfully."},
            status=status.HTTP_200_OK,
        )

    # -----------------------------------------------------
    # Resign Teacher
    # -----------------------------------------------------

    @action(detail=True, methods=["post"])
    def resign(self, request, pk=None):

        teacher = self.get_object()

        teacher.status = Teacher.Status.RESIGNED
        teacher.save()

        TeacherStatusHistory.objects.create(
            teacher=teacher,
            status=Teacher.Status.RESIGNED,
            reason=request.data.get("reason", ""),
            effective_date=request.data.get("effective_date"),
            changed_by=request.user,
        )

        return Response(
            {"message": "Teacher resignation recorded successfully."},
            status=status.HTTP_200_OK,
        )

    # -----------------------------------------------------
    # Retire Teacher
    # -----------------------------------------------------

    @action(detail=True, methods=["post"])
    def retire(self, request, pk=None):

        teacher = self.get_object()

        teacher.status = Teacher.Status.RETIRED
        teacher.save()

        TeacherStatusHistory.objects.create(
            teacher=teacher,
            status=Teacher.Status.RETIRED,
            reason=request.data.get("reason", ""),
            effective_date=request.data.get("effective_date"),
            changed_by=request.user,
        )

        return Response(
            {"message": "Teacher retired successfully."},
            status=status.HTTP_200_OK,
        )

    # -----------------------------------------------------
    # Terminate Teacher
    # -----------------------------------------------------

    @action(detail=True, methods=["post"])
    def terminate(self, request, pk=None):

        teacher = self.get_object()

        teacher.status = Teacher.Status.TERMINATED
        teacher.save()

        TeacherStatusHistory.objects.create(
            teacher=teacher,
            status=Teacher.Status.TERMINATED,
            reason=request.data.get("reason", ""),
            effective_date=request.data.get("effective_date"),
            changed_by=request.user,
        )

        return Response(
            {"message": "Teacher terminated successfully."},
            status=status.HTTP_200_OK,
        )


# ==========================================================
# Teacher Qualification
# ==========================================================

class TeacherQualificationViewSet(viewsets.ModelViewSet):

    queryset = TeacherQualification.objects.all()

    serializer_class = TeacherQualificationSerializer


# ==========================================================
# Teacher Experience
# ==========================================================

class TeacherExperienceViewSet(viewsets.ModelViewSet):

    queryset = TeacherExperience.objects.all()

    serializer_class = TeacherExperienceSerializer


# ==========================================================
# Teacher Documents
# ==========================================================

class TeacherDocumentViewSet(viewsets.ModelViewSet):

    queryset = TeacherDocument.objects.all()

    serializer_class = TeacherDocumentSerializer

    parser_classes = [MultiPartParser, FormParser]


# ==========================================================
# Emergency Contacts
# ==========================================================

class TeacherEmergencyContactViewSet(viewsets.ModelViewSet):

    queryset = TeacherEmergencyContact.objects.all()

    serializer_class = TeacherEmergencyContactSerializer


# ==========================================================
# Status History
# ==========================================================

class TeacherStatusHistoryViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = TeacherStatusHistory.objects.all()

    serializer_class = TeacherStatusHistorySerializer