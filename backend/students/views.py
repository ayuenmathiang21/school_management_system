from django.db.models import Q

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser

from .models import (
    Student,
    Parent,
    StudentParent,
    StudentMedicalRecord,
    StudentDocument,
    EmergencyContact,
    StudentStatusHistory,
)

from .serializers import (
    StudentSerializer,
    StudentListSerializer,
    StudentDetailSerializer,
    ParentSerializer,
    StudentParentSerializer,
    StudentMedicalRecordSerializer,
    StudentDocumentSerializer,
    EmergencyContactSerializer,
    StudentStatusHistorySerializer,
)


# ===========================================================
# Student ViewSet
# ===========================================================

class StudentViewSet(viewsets.ModelViewSet):
    queryset = Student.objects.all().order_by("admission_number")
    parser_classes = [MultiPartParser, FormParser]

    def get_serializer_class(self):

        if self.action == "list":
            return StudentListSerializer

        if self.action == "retrieve":
            return StudentDetailSerializer

        return StudentSerializer

    def get_queryset(self):
        queryset = Student.objects.all()

        search = self.request.query_params.get("search")
        status = self.request.query_params.get("status")

        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search)
                | Q(last_name__icontains=search)
                | Q(admission_number__icontains=search)
            )

        if status:
            queryset = queryset.filter(current_status=status)

        return queryset.order_by("admission_number")

    @action(detail=True, methods=["post"])
    def graduate(self, request, pk=None):

        student = self.get_object()

        student.current_status = Student.Status.GRADUATED
        student.save()

        StudentStatusHistory.objects.create(
            student=student,
            status=Student.Status.GRADUATED,
            reason="Graduated",
            effective_date=request.data.get("effective_date"),
            changed_by=request.user
        )

        return Response(
            {"message": "Student graduated successfully."},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"])
    def suspend(self, request, pk=None):

        student = self.get_object()

        student.current_status = Student.Status.SUSPENDED
        student.save()

        StudentStatusHistory.objects.create(
            student=student,
            status=Student.Status.SUSPENDED,
            reason=request.data.get("reason", ""),
            effective_date=request.data.get("effective_date"),
            changed_by=request.user
        )

        return Response(
            {"message": "Student suspended successfully."},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"])
    def withdraw(self, request, pk=None):

        student = self.get_object()

        student.current_status = Student.Status.WITHDRAWN
        student.save()

        StudentStatusHistory.objects.create(
            student=student,
            status=Student.Status.WITHDRAWN,
            reason=request.data.get("reason", ""),
            effective_date=request.data.get("effective_date"),
            changed_by=request.user
        )

        return Response(
            {"message": "Student withdrawn successfully."},
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):

        student = self.get_object()

        student.current_status = Student.Status.ACTIVE
        student.save()

        StudentStatusHistory.objects.create(
            student=student,
            status=Student.Status.ACTIVE,
            reason="Activated",
            effective_date=request.data.get("effective_date"),
            changed_by=request.user
        )

        return Response(
            {"message": "Student activated successfully."},
            status=status.HTTP_200_OK
        )


# ===========================================================
# Parent
# ===========================================================

class ParentViewSet(viewsets.ModelViewSet):
    queryset = Parent.objects.all()
    serializer_class = ParentSerializer


# ===========================================================
# Student Parent Relationship
# ===========================================================

class StudentParentViewSet(viewsets.ModelViewSet):
    queryset = StudentParent.objects.all()
    serializer_class = StudentParentSerializer


# ===========================================================
# Medical Record
# ===========================================================

class StudentMedicalRecordViewSet(viewsets.ModelViewSet):
    queryset = StudentMedicalRecord.objects.all()
    serializer_class = StudentMedicalRecordSerializer


# ===========================================================
# Student Documents
# ===========================================================

class StudentDocumentViewSet(viewsets.ModelViewSet):
    queryset = StudentDocument.objects.all()
    serializer_class = StudentDocumentSerializer
    parser_classes = [MultiPartParser, FormParser]


# ===========================================================
# Emergency Contacts
# ===========================================================

class EmergencyContactViewSet(viewsets.ModelViewSet):
    queryset = EmergencyContact.objects.all()
    serializer_class = EmergencyContactSerializer


# ===========================================================
# Student Status History
# ===========================================================

class StudentStatusHistoryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StudentStatusHistory.objects.all()
    serializer_class = StudentStatusHistorySerializer