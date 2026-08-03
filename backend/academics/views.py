from django.db.models import Q

from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import (
    Department,
    AcademicYear,
    Term,
    Classroom,
    SchoolClass,
    Section,
    SubjectCategory,
    Subject,
    TeacherSubjectAssignment,
    ClassTeacherAssignment,
    StudentEnrollment,
    StudentPromotion,
    Timetable,
)

from .serializers import (
    DepartmentSerializer,
    AcademicYearSerializer,
    TermSerializer,
    ClassroomSerializer,
    SchoolClassSerializer,
    SchoolClassListSerializer,
    SectionSerializer,
    SubjectCategorySerializer,
    SubjectSerializer,
    SubjectListSerializer,
    TeacherSubjectAssignmentSerializer,
    ClassTeacherAssignmentSerializer,
    StudentEnrollmentSerializer,
    StudentPromotionSerializer,
    TimetableSerializer,
)


# ==========================================================
# Department
# ==========================================================

class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all().order_by("department_name")
    serializer_class = DepartmentSerializer

    def get_queryset(self):
        queryset = Department.objects.all()

        search = self.request.query_params.get("search")

        if search:
            queryset = queryset.filter(
                Q(department_name__icontains=search)
                | Q(department_code__icontains=search)
            )

        return queryset.order_by("department_name")


# ==========================================================
# Academic Year
# ==========================================================

class AcademicYearViewSet(viewsets.ModelViewSet):
    queryset = AcademicYear.objects.all().order_by("-start_date")
    serializer_class = AcademicYearSerializer

    def get_queryset(self):
        queryset = AcademicYear.objects.all()

        current = self.request.query_params.get("current")

        if current == "true":
            queryset = queryset.filter(is_current=True)

        return queryset.order_by("-start_date")

    @action(detail=True, methods=["post"])
    def set_current(self, request, pk=None):
        academic_year = self.get_object()

        AcademicYear.objects.update(is_current=False)

        academic_year.is_current = True
        academic_year.save()

        return Response(
            {"message": "Current academic year updated successfully."},
            status=status.HTTP_200_OK,
        )


# ==========================================================
# Term
# ==========================================================

class TermViewSet(viewsets.ModelViewSet):
    queryset = Term.objects.all().order_by("start_date")
    serializer_class = TermSerializer

    def get_queryset(self):
        queryset = Term.objects.select_related(
            "academic_year"
        )

        academic_year = self.request.query_params.get("academic_year")

        if academic_year:
            queryset = queryset.filter(
                academic_year_id=academic_year
            )

        return queryset.order_by("start_date")
# ==========================================================
# Classroom ViewSet
# ==========================================================

class ClassroomViewSet(viewsets.ModelViewSet):
    queryset = Classroom.objects.all().order_by("room_number")
    serializer_class = ClassroomSerializer

    def get_queryset(self):
        queryset = Classroom.objects.all()

        search = self.request.query_params.get("search")
        building = self.request.query_params.get("building")

        if search:
            queryset = queryset.filter(
                Q(room_number__icontains=search)
                | Q(building__icontains=search)
            )

        if building:
            queryset = queryset.filter(
                building__icontains=building
            )

        return queryset.order_by("room_number")


# ==========================================================
# School Class ViewSet
# ==========================================================

class SchoolClassViewSet(viewsets.ModelViewSet):
    queryset = SchoolClass.objects.select_related(
        "department"
    ).all()

    def get_serializer_class(self):
        if self.action == "list":
            return SchoolClassListSerializer

        return SchoolClassSerializer

    def get_queryset(self):
        queryset = SchoolClass.objects.select_related(
            "department"
        )

        search = self.request.query_params.get("search")
        department = self.request.query_params.get("department")

        if search:
            queryset = queryset.filter(
                Q(class_name__icontains=search)
                | Q(class_code__icontains=search)
            )

        if department:
            queryset = queryset.filter(
                department_id=department
            )

        return queryset.order_by("class_name")


# ==========================================================
# Section ViewSet
# ==========================================================

class SectionViewSet(viewsets.ModelViewSet):
    queryset = Section.objects.select_related(
        "school_class",
        "classroom",
    ).all()

    serializer_class = SectionSerializer

    def get_queryset(self):
        queryset = Section.objects.select_related(
            "school_class",
            "classroom",
        )

        school_class = self.request.query_params.get("class")
        classroom = self.request.query_params.get("classroom")
        search = self.request.query_params.get("search")

        if school_class:
            queryset = queryset.filter(
                school_class_id=school_class
            )

        if classroom:
            queryset = queryset.filter(
                classroom_id=classroom
            )

        if search:
            queryset = queryset.filter(
                Q(section_name__icontains=search)
                | Q(school_class__class_name__icontains=search)
            )

        return queryset.order_by(
            "school_class__class_name",
            "section_name",
        )

    @action(detail=True, methods=["get"])
    def students(self, request, pk=None):
        """
        Returns all student enrollments
        in this section.
        """

        section = self.get_object()

        enrollments = StudentEnrollment.objects.filter(
            section=section
        ).select_related(
            "student",
            "school_class",
            "academic_year",
        )

        serializer = StudentEnrollmentSerializer(
            enrollments,
            many=True,
        )

        return Response(serializer.data)

# ==========================================================
# Subject Category ViewSet
# ==========================================================

class SubjectCategoryViewSet(viewsets.ModelViewSet):
    queryset = SubjectCategory.objects.all().order_by("category_name")
    serializer_class = SubjectCategorySerializer

    def get_queryset(self):
        queryset = SubjectCategory.objects.all()

        search = self.request.query_params.get("search")

        if search:
            queryset = queryset.filter(
                category_name__icontains=search
            )

        return queryset.order_by("category_name")


# ==========================================================
# Subject ViewSet
# ==========================================================

class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.select_related(
        "department",
        "category",
    ).all()

    def get_serializer_class(self):
        if self.action == "list":
            return SubjectListSerializer

        return SubjectSerializer

    def get_queryset(self):
        queryset = Subject.objects.select_related(
            "department",
            "category",
        )

        search = self.request.query_params.get("search")
        department = self.request.query_params.get("department")
        category = self.request.query_params.get("category")

        if search:
            queryset = queryset.filter(
                Q(subject_name__icontains=search)
                | Q(subject_code__icontains=search)
            )

        if department:
            queryset = queryset.filter(
                department_id=department
            )

        if category:
            queryset = queryset.filter(
                category_id=category
            )

        return queryset.order_by("subject_name")

    @action(detail=True, methods=["get"])
    def teachers(self, request, pk=None):
        """
        Returns all teachers assigned
        to this subject.
        """

        subject = self.get_object()

        assignments = TeacherSubjectAssignment.objects.filter(
            subject=subject
        ).select_related(
            "teacher",
            "school_class",
            "section",
            "academic_year",
            "term",
        )

        serializer = TeacherSubjectAssignmentSerializer(
            assignments,
            many=True,
        )

        return Response(serializer.data)


# ==========================================================
# Teacher Subject Assignment ViewSet
# ==========================================================

class TeacherSubjectAssignmentViewSet(viewsets.ModelViewSet):
    queryset = TeacherSubjectAssignment.objects.select_related(
        "teacher",
        "subject",
        "school_class",
        "section",
        "academic_year",
        "term",
    ).all()

    serializer_class = TeacherSubjectAssignmentSerializer

    def get_queryset(self):
        queryset = TeacherSubjectAssignment.objects.select_related(
            "teacher",
            "subject",
            "school_class",
            "section",
            "academic_year",
            "term",
        )

        teacher = self.request.query_params.get("teacher")
        subject = self.request.query_params.get("subject")
        school_class = self.request.query_params.get("class")
        academic_year = self.request.query_params.get("academic_year")
        term = self.request.query_params.get("term")

        if teacher:
            queryset = queryset.filter(
                teacher_id=teacher
            )

        if subject:
            queryset = queryset.filter(
                subject_id=subject
            )

        if school_class:
            queryset = queryset.filter(
                school_class_id=school_class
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
            "teacher__last_name",
            "subject__subject_name",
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
    def by_class(self, request):
        school_class = request.query_params.get("class")

        queryset = self.get_queryset()

        if school_class:
            queryset = queryset.filter(
                school_class_id=school_class
            )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

# ==========================================================
# Class Teacher Assignment ViewSet
# ==========================================================

class ClassTeacherAssignmentViewSet(viewsets.ModelViewSet):
    queryset = ClassTeacherAssignment.objects.select_related(
        "teacher",
        "school_class",
        "section",
        "academic_year",
        "term",
    ).all()

    serializer_class = ClassTeacherAssignmentSerializer

    def get_queryset(self):
        queryset = ClassTeacherAssignment.objects.select_related(
            "teacher",
            "school_class",
            "section",
            "academic_year",
            "term",
        )

        teacher = self.request.query_params.get("teacher")
        school_class = self.request.query_params.get("class")
        academic_year = self.request.query_params.get("academic_year")
        term = self.request.query_params.get("term")

        if teacher:
            queryset = queryset.filter(teacher_id=teacher)

        if school_class:
            queryset = queryset.filter(school_class_id=school_class)

        if academic_year:
            queryset = queryset.filter(academic_year_id=academic_year)

        if term:
            queryset = queryset.filter(term_id=term)

        return queryset.order_by(
            "school_class__class_name",
            "section__section_name",
        )


# ==========================================================
# Student Enrollment ViewSet
# ==========================================================

class StudentEnrollmentViewSet(viewsets.ModelViewSet):
    queryset = StudentEnrollment.objects.select_related(
        "student",
        "school_class",
        "section",
        "academic_year",
    ).all()

    serializer_class = StudentEnrollmentSerializer

    def get_queryset(self):
        queryset = StudentEnrollment.objects.select_related(
            "student",
            "school_class",
            "section",
            "academic_year",
        )

        student = self.request.query_params.get("student")
        school_class = self.request.query_params.get("class")
        section = self.request.query_params.get("section")
        academic_year = self.request.query_params.get("academic_year")
        status_param = self.request.query_params.get("status")

        if student:
            queryset = queryset.filter(student_id=student)

        if school_class:
            queryset = queryset.filter(school_class_id=school_class)

        if section:
            queryset = queryset.filter(section_id=section)

        if academic_year:
            queryset = queryset.filter(academic_year_id=academic_year)

        if status_param:
            queryset = queryset.filter(status=status_param)

        return queryset.order_by(
            "student__last_name",
            "student__first_name",
        )

    @action(detail=False, methods=["get"])
    def by_student(self, request):
        student = request.query_params.get("student")

        queryset = self.get_queryset()

        if student:
            queryset = queryset.filter(student_id=student)

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def by_class(self, request):
        school_class = request.query_params.get("class")

        queryset = self.get_queryset()

        if school_class:
            queryset = queryset.filter(school_class_id=school_class)

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)


# ==========================================================
# Student Promotion ViewSet
# ==========================================================

class StudentPromotionViewSet(viewsets.ModelViewSet):
    queryset = StudentPromotion.objects.select_related(
        "student",
        "from_class",
        "to_class",
        "academic_year",
        "promoted_by",
    ).all()

    serializer_class = StudentPromotionSerializer

    def get_queryset(self):
        queryset = StudentPromotion.objects.select_related(
            "student",
            "from_class",
            "to_class",
            "academic_year",
            "promoted_by",
        )

        student = self.request.query_params.get("student")
        academic_year = self.request.query_params.get("academic_year")

        if student:
            queryset = queryset.filter(student_id=student)

        if academic_year:
            queryset = queryset.filter(
                academic_year_id=academic_year
            )

        return queryset.order_by("-promoted_date")

    @action(detail=True, methods=["post"])
    def apply(self, request, pk=None):
        """
        Apply the promotion by updating the student's
        enrollment for the specified academic year.
        """

        promotion = self.get_object()

        enrollment = StudentEnrollment.objects.filter(
            student=promotion.student,
            academic_year=promotion.academic_year,
        ).first()

        if enrollment:
            enrollment.school_class = promotion.to_class
            enrollment.status = (
                StudentEnrollment.EnrollmentStatus.PROMOTED
            )
            enrollment.save()

        return Response(
            {"message": "Promotion applied successfully."},
            status=status.HTTP_200_OK,
        )

# ==========================================================
# Timetable ViewSet
# ==========================================================

class TimetableViewSet(viewsets.ModelViewSet):
    queryset = Timetable.objects.select_related(
        "school_class",
        "section",
        "subject",
        "teacher",
        "classroom",
        "academic_year",
        "term",
    ).all()

    serializer_class = TimetableSerializer

    def get_queryset(self):
        queryset = Timetable.objects.select_related(
            "school_class",
            "section",
            "subject",
            "teacher",
            "classroom",
            "academic_year",
            "term",
        )

        teacher = self.request.query_params.get("teacher")
        school_class = self.request.query_params.get("class")
        section = self.request.query_params.get("section")
        classroom = self.request.query_params.get("classroom")
        subject = self.request.query_params.get("subject")
        academic_year = self.request.query_params.get("academic_year")
        term = self.request.query_params.get("term")
        weekday = self.request.query_params.get("weekday")

        if teacher:
            queryset = queryset.filter(teacher_id=teacher)

        if school_class:
            queryset = queryset.filter(school_class_id=school_class)

        if section:
            queryset = queryset.filter(section_id=section)

        if classroom:
            queryset = queryset.filter(classroom_id=classroom)

        if subject:
            queryset = queryset.filter(subject_id=subject)

        if academic_year:
            queryset = queryset.filter(
                academic_year_id=academic_year
            )

        if term:
            queryset = queryset.filter(term_id=term)

        if weekday:
            queryset = queryset.filter(weekday=weekday)

        return queryset.order_by(
            "weekday",
            "start_time",
        )

    # --------------------------------------------------
    # Timetable by Teacher
    # --------------------------------------------------

    @action(detail=False, methods=["get"])
    def by_teacher(self, request):
        teacher = request.query_params.get("teacher")

        queryset = self.get_queryset()

        if teacher:
            queryset = queryset.filter(teacher_id=teacher)

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    # --------------------------------------------------
    # Timetable by Class
    # --------------------------------------------------

    @action(detail=False, methods=["get"])
    def by_class(self, request):
        school_class = request.query_params.get("class")

        queryset = self.get_queryset()

        if school_class:
            queryset = queryset.filter(
                school_class_id=school_class
            )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    # --------------------------------------------------
    # Timetable by Section
    # --------------------------------------------------

    @action(detail=False, methods=["get"])
    def by_section(self, request):
        section = request.query_params.get("section")

        queryset = self.get_queryset()

        if section:
            queryset = queryset.filter(section_id=section)

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    # --------------------------------------------------
    # Timetable by Classroom
    # --------------------------------------------------

    @action(detail=False, methods=["get"])
    def by_classroom(self, request):
        classroom = request.query_params.get("classroom")

        queryset = self.get_queryset()

        if classroom:
            queryset = queryset.filter(
                classroom_id=classroom
            )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    # --------------------------------------------------
    # Timetable by Weekday
    # --------------------------------------------------

    @action(detail=False, methods=["get"])
    def by_weekday(self, request):
        weekday = request.query_params.get("weekday")

        queryset = self.get_queryset()

        if weekday:
            queryset = queryset.filter(
                weekday=weekday
            )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)