from django.db.models import Count, Q

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    AttendanceSession,
    AttendanceRecord,
    TeacherAttendance,
    AttendanceSummary,
)

from .serializers import (
    AttendanceSessionSerializer,
    AttendanceRecordSerializer,
    TeacherAttendanceSerializer,
    AttendanceSummarySerializer,
)


# ==========================================================
# Attendance Session ViewSet
# ==========================================================

class AttendanceSessionViewSet(viewsets.ModelViewSet):
    queryset = AttendanceSession.objects.select_related(
        "teacher",
        "school_class",
        "section",
        "subject",
        "academic_year",
        "term",
        "timetable",
    ).all()

    serializer_class = AttendanceSessionSerializer

    def get_queryset(self):
        queryset = AttendanceSession.objects.select_related(
            "teacher",
            "school_class",
            "section",
            "subject",
            "academic_year",
            "term",
            "timetable",
        )

        attendance_date = self.request.query_params.get("date")
        teacher = self.request.query_params.get("teacher")
        school_class = self.request.query_params.get("class")
        section = self.request.query_params.get("section")
        subject = self.request.query_params.get("subject")
        academic_year = self.request.query_params.get("academic_year")
        term = self.request.query_params.get("term")

        if attendance_date:
            queryset = queryset.filter(attendance_date=attendance_date)

        if teacher:
            queryset = queryset.filter(teacher_id=teacher)

        if school_class:
            queryset = queryset.filter(school_class_id=school_class)

        if section:
            queryset = queryset.filter(section_id=section)

        if subject:
            queryset = queryset.filter(subject_id=subject)

        if academic_year:
            queryset = queryset.filter(academic_year_id=academic_year)

        if term:
            queryset = queryset.filter(term_id=term)

        return queryset.order_by("-attendance_date")

    @action(detail=True, methods=["get"])
    def records(self, request, pk=None):
        session = self.get_object()

        records = AttendanceRecord.objects.filter(
            session=session
        ).select_related(
            "enrollment__student",
        )

        serializer = AttendanceRecordSerializer(
            records,
            many=True,
        )

        return Response(serializer.data)


# ==========================================================
# Attendance Record ViewSet
# ==========================================================

class AttendanceRecordViewSet(viewsets.ModelViewSet):
    queryset = AttendanceRecord.objects.select_related(
        "session",
        "enrollment__student",
        "recorded_by",
    ).all()

    serializer_class = AttendanceRecordSerializer

    def get_queryset(self):
        queryset = AttendanceRecord.objects.select_related(
            "session",
            "enrollment__student",
            "recorded_by",
        )

        student = self.request.query_params.get("student")
        session = self.request.query_params.get("session")
        status_filter = self.request.query_params.get("status")

        if student:
            queryset = queryset.filter(
                enrollment__student_id=student
            )

        if session:
            queryset = queryset.filter(
                session_id=session
            )

        if status_filter:
            queryset = queryset.filter(
                status=status_filter
            )

        return queryset.order_by(
            "enrollment__student__last_name",
            "enrollment__student__first_name",
        )

    @action(detail=False, methods=["get"])
    def by_student(self, request):

        student = request.query_params.get("student")

        queryset = self.get_queryset()

        if student:
            queryset = queryset.filter(
                enrollment__student_id=student
            )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def summary(self, request):

        queryset = self.get_queryset()

        summary = queryset.values(
            "status"
        ).annotate(
            total=Count("attendance_id")
        )

        return Response(summary)
# ==========================================================
# Teacher Attendance ViewSet
# ==========================================================

class TeacherAttendanceViewSet(viewsets.ModelViewSet):
    queryset = TeacherAttendance.objects.select_related(
        "teacher",
        "recorded_by",
    ).all()

    serializer_class = TeacherAttendanceSerializer

    def get_queryset(self):
        queryset = TeacherAttendance.objects.select_related(
            "teacher",
            "recorded_by",
        )

        teacher = self.request.query_params.get("teacher")
        attendance_date = self.request.query_params.get("date")
        status_filter = self.request.query_params.get("status")

        if teacher:
            queryset = queryset.filter(
                teacher_id=teacher
            )

        if attendance_date:
            queryset = queryset.filter(
                attendance_date=attendance_date
            )

        if status_filter:
            queryset = queryset.filter(
                status=status_filter
            )

        return queryset.order_by(
            "-attendance_date",
            "teacher__last_name",
        )

    @action(detail=False, methods=["get"])
    def by_teacher(self, request):

        teacher = request.query_params.get("teacher")

        queryset = self.get_queryset()

        if teacher:
            queryset = queryset.filter(
                teacher_id=teacher
            )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def summary(self, request):

        queryset = self.get_queryset()

        summary = queryset.values(
            "status"
        ).annotate(
            total=Count("attendance_id")
        )

        return Response(summary)


# ==========================================================
# Attendance Summary ViewSet
# ==========================================================

class AttendanceSummaryViewSet(viewsets.ModelViewSet):
    queryset = AttendanceSummary.objects.select_related(
        "enrollment__student",
        "academic_year",
        "term",
    ).all()

    serializer_class = AttendanceSummarySerializer

    def get_queryset(self):
        queryset = AttendanceSummary.objects.select_related(
            "enrollment__student",
            "academic_year",
            "term",
        )

        student = self.request.query_params.get("student")
        academic_year = self.request.query_params.get("academic_year")
        term = self.request.query_params.get("term")

        if student:
            queryset = queryset.filter(
                enrollment__student_id=student
            )

        if academic_year:
            queryset = queryset.filter(
                academic_year_id=academic_year
            )

        if term:
            queryset = queryset.filter(
                term_id=term
            )

        return queryset.order_by(
            "enrollment__student__last_name",
            "enrollment__student__first_name",
        )

    @action(detail=False, methods=["get"])
    def by_student(self, request):

        student = request.query_params.get("student")

        queryset = self.get_queryset()

        if student:
            queryset = queryset.filter(
                enrollment__student_id=student
            )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def statistics(self, request):
        """
        Returns attendance statistics.
        """

        queryset = self.get_queryset()

        total_students = queryset.count()

        average_attendance = (
            sum(
                summary.attendance_percentage
                for summary in queryset
            ) / total_students
            if total_students > 0
            else 0
        )

        return Response(
            {
                "total_students": total_students,
                "average_attendance_percentage": round(
                    average_attendance,
                    2,
                ),
            },
            status=status.HTTP_200_OK,
        )