from django.db.models import Avg, Count

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    ExamType,
    Exam,
    ExamSchedule,
    GradeScale,
    StudentMark,
    ReportCard,
    ResultPublication,
)

from .serializers import (
    ExamTypeSerializer,
    ExamSerializer,
    ExamScheduleSerializer,
    GradeScaleSerializer,
    StudentMarkSerializer,
    ReportCardSerializer,
    ResultPublicationSerializer,
)


# ==========================================================
# Exam Type ViewSet
# ==========================================================

class ExamTypeViewSet(viewsets.ModelViewSet):
    queryset = ExamType.objects.all()
    serializer_class = ExamTypeSerializer

    def get_queryset(self):
        queryset = ExamType.objects.all()

        name = self.request.query_params.get("name")
        active = self.request.query_params.get("active")

        if name:
            queryset = queryset.filter(name__icontains=name)

        if active is not None:
            queryset = queryset.filter(
                is_active=active.lower() == "true"
            )

        return queryset.order_by("name")


# ==========================================================
# Exam ViewSet
# ==========================================================

class ExamViewSet(viewsets.ModelViewSet):
    queryset = Exam.objects.select_related(
        "exam_type",
        "academic_year",
        "term",
    ).all()

    serializer_class = ExamSerializer

    def get_queryset(self):
        queryset = Exam.objects.select_related(
            "exam_type",
            "academic_year",
            "term",
        )

        exam_type = self.request.query_params.get("exam_type")
        academic_year = self.request.query_params.get("academic_year")
        term = self.request.query_params.get("term")
        status_filter = self.request.query_params.get("status")

        if exam_type:
            queryset = queryset.filter(
                exam_type_id=exam_type
            )

        if academic_year:
            queryset = queryset.filter(
                academic_year_id=academic_year
            )

        if term:
            queryset = queryset.filter(
                term_id=term
            )

        if status_filter:
            queryset = queryset.filter(
                status=status_filter
            )

        return queryset.order_by("-start_date")

    @action(detail=True, methods=["get"])
    def schedules(self, request, pk=None):

        exam = self.get_object()

        schedules = ExamSchedule.objects.filter(
            exam=exam
        )

        serializer = ExamScheduleSerializer(
            schedules,
            many=True,
        )

        return Response(serializer.data)

# ==========================================================
# Exam Schedule ViewSet
# ==========================================================

class ExamScheduleViewSet(viewsets.ModelViewSet):
    queryset = ExamSchedule.objects.select_related(
        "exam",
        "subject",
        "school_class",
        "section",
        "examiner",
        "classroom",
    ).all()

    serializer_class = ExamScheduleSerializer

    def get_queryset(self):
        queryset = ExamSchedule.objects.select_related(
            "exam",
            "subject",
            "school_class",
            "section",
            "examiner",
            "classroom",
        )

        exam = self.request.query_params.get("exam")
        subject = self.request.query_params.get("subject")
        school_class = self.request.query_params.get("class")
        section = self.request.query_params.get("section")
        examiner = self.request.query_params.get("teacher")
        exam_date = self.request.query_params.get("date")

        if exam:
            queryset = queryset.filter(exam_id=exam)

        if subject:
            queryset = queryset.filter(subject_id=subject)

        if school_class:
            queryset = queryset.filter(school_class_id=school_class)

        if section:
            queryset = queryset.filter(section_id=section)

        if examiner:
            queryset = queryset.filter(examiner_id=examiner)

        if exam_date:
            queryset = queryset.filter(exam_date=exam_date)

        return queryset.order_by(
            "exam_date",
            "start_time",
        )

    @action(detail=False, methods=["get"])
    def today(self, request):

        from django.utils import timezone

        today = timezone.now().date()

        queryset = self.get_queryset().filter(
            exam_date=today
        )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def by_teacher(self, request):

        teacher = request.query_params.get("teacher")

        queryset = self.get_queryset()

        if teacher:
            queryset = queryset.filter(
                examiner_id=teacher
            )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)


# ==========================================================
# Grade Scale ViewSet
# ==========================================================

class GradeScaleViewSet(viewsets.ModelViewSet):
    queryset = GradeScale.objects.all()
    serializer_class = GradeScaleSerializer

    def get_queryset(self):
        queryset = GradeScale.objects.all()

        grade = self.request.query_params.get("grade")
        passing = self.request.query_params.get("passing")

        if grade:
            queryset = queryset.filter(
                grade__icontains=grade
            )

        if passing is not None:
            queryset = queryset.filter(
                is_pass=passing.lower() == "true"
            )

        return queryset.order_by(
            "-minimum_score"
        )

    @action(detail=False, methods=["get"])
    def passing(self, request):

        queryset = GradeScale.objects.filter(
            is_pass=True
        )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def failing(self, request):

        queryset = GradeScale.objects.filter(
            is_pass=False
        )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)


# ==========================================================
# Student Mark ViewSet
# ==========================================================

class StudentMarkViewSet(viewsets.ModelViewSet):
    queryset = StudentMark.objects.select_related(
        "exam_schedule",
        "exam_schedule__exam",
        "exam_schedule__subject",
        "enrollment",
        "enrollment__student",
        "grade",
    ).all()

    serializer_class = StudentMarkSerializer

    def get_queryset(self):
        queryset = StudentMark.objects.select_related(
            "exam_schedule",
            "exam_schedule__exam",
            "exam_schedule__subject",
            "enrollment",
            "enrollment__student",
            "grade",
        )

        student = self.request.query_params.get("student")
        exam = self.request.query_params.get("exam")
        subject = self.request.query_params.get("subject")
        school_class = self.request.query_params.get("class")
        section = self.request.query_params.get("section")
        grade = self.request.query_params.get("grade")

        if student:
            queryset = queryset.filter(
                enrollment__student_id=student
            )

        if exam:
            queryset = queryset.filter(
                exam_schedule__exam_id=exam
            )

        if subject:
            queryset = queryset.filter(
                exam_schedule__subject_id=subject
            )

        if school_class:
            queryset = queryset.filter(
                exam_schedule__school_class_id=school_class
            )

        if section:
            queryset = queryset.filter(
                exam_schedule__section_id=section
            )

        if grade:
            queryset = queryset.filter(
                grade__grade=grade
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
    def by_exam(self, request):

        exam = request.query_params.get("exam")

        queryset = self.get_queryset()

        if exam:
            queryset = queryset.filter(
                exam_schedule__exam_id=exam
            )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def statistics(self, request):

        queryset = self.get_queryset()

        statistics = queryset.aggregate(
            average_marks=Avg("marks_obtained"),
            average_percentage=Avg("percentage"),
            total_marks=Count("student_mark_id"),
        )

        return Response(statistics)

    @action(detail=False, methods=["get"])
    def grade_distribution(self, request):

        distribution = (
            self.get_queryset()
            .values("grade__grade")
            .annotate(total=Count("student_mark_id"))
            .order_by("grade__grade")
        )

        return Response(distribution)


# ==========================================================
# Report Card ViewSet
# ==========================================================

class ReportCardViewSet(viewsets.ModelViewSet):
    queryset = ReportCard.objects.select_related(
        "exam",
        "enrollment",
        "enrollment__student",
        "overall_grade",
    ).all()

    serializer_class = ReportCardSerializer

    def get_queryset(self):
        queryset = ReportCard.objects.select_related(
            "exam",
            "enrollment",
            "enrollment__student",
            "overall_grade",
        )

        student = self.request.query_params.get("student")
        exam = self.request.query_params.get("exam")
        grade = self.request.query_params.get("grade")

        if student:
            queryset = queryset.filter(
                enrollment__student_id=student
            )

        if exam:
            queryset = queryset.filter(
                exam_id=exam
            )

        if grade:
            queryset = queryset.filter(
                overall_grade__grade=grade
            )

        return queryset.order_by(
            "class_rank",
            "-average_marks",
        )

    @action(detail=False, methods=["get"])
    def rankings(self, request):

        queryset = self.get_queryset().order_by(
            "class_rank"
        )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def top_students(self, request):

        queryset = self.get_queryset().order_by(
            "-average_marks"
        )[:10]

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def statistics(self, request):

        queryset = self.get_queryset()

        stats = queryset.aggregate(
            average_marks=Avg("average_marks"),
            average_gpa=Avg("gpa"),
            total_students=Count("report_card_id"),
        )

        return Response(stats)

# ==========================================================
# Result Publication ViewSet
# ==========================================================

class ResultPublicationViewSet(viewsets.ModelViewSet):
    queryset = ResultPublication.objects.select_related(
        "exam",
        "published_by",
    ).all()

    serializer_class = ResultPublicationSerializer

    def get_queryset(self):
        queryset = ResultPublication.objects.select_related(
            "exam",
            "published_by",
        )

        exam = self.request.query_params.get("exam")
        published = self.request.query_params.get("published")

        if exam:
            queryset = queryset.filter(
                exam_id=exam
            )

        if published is not None:
            queryset = queryset.filter(
                is_published=published.lower() == "true"
            )

        return queryset.order_by(
            "-publication_date"
        )

    @action(detail=True, methods=["post"])
    def publish(self, request, pk=None):
        """
        Publish examination results.
        """

        publication = self.get_object()

        publication.is_published = True
        publication.published_by = request.user
        publication.save()

        serializer = self.get_serializer(publication)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"])
    def unpublish(self, request, pk=None):
        """
        Hide examination results.
        """

        publication = self.get_object()

        publication.is_published = False
        publication.save()

        serializer = self.get_serializer(publication)

        return Response(
            serializer.data,
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"])
    def published(self, request):

        queryset = self.get_queryset().filter(
            is_published=True
        )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def unpublished(self, request):

        queryset = self.get_queryset().filter(
            is_published=False
        )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)


# ==========================================================
# Examination Dashboard ViewSet
# ==========================================================

class ExaminationDashboardViewSet(viewsets.ViewSet):
    """
    Dashboard statistics for examinations.
    """

    @action(detail=False, methods=["get"])
    def summary(self, request):

        return Response(
            {
                "exam_types": ExamType.objects.count(),
                "exams": Exam.objects.count(),
                "exam_schedules": ExamSchedule.objects.count(),
                "grade_scales": GradeScale.objects.count(),
                "student_marks": StudentMark.objects.count(),
                "report_cards": ReportCard.objects.count(),
                "published_results": ResultPublication.objects.filter(
                    is_published=True
                ).count(),
            }
        )

    @action(detail=False, methods=["get"])
    def performance(self, request):

        performance = StudentMark.objects.aggregate(
            average_marks=Avg("marks_obtained"),
            average_percentage=Avg("percentage"),
            total_records=Count("student_mark_id"),
        )

        return Response(performance)

    @action(detail=False, methods=["get"])
    def grade_distribution(self, request):

        distribution = (
            StudentMark.objects.values("grade__grade")
            .annotate(total=Count("student_mark_id"))
            .order_by("grade__grade")
        )

        return Response(distribution)

    @action(detail=False, methods=["get"])
    def report_card_statistics(self, request):

        statistics = ReportCard.objects.aggregate(
            average_marks=Avg("average_marks"),
            average_gpa=Avg("gpa"),
            total_report_cards=Count("report_card_id"),
        )

        return Response(statistics)

