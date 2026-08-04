import uuid

from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError

from academics.models import (
    AcademicYear,
    Term,
    Subject,
    SchoolClass,
    Section,
    Classroom,
    StudentEnrollment,
)

from teachers.models import Teacher


# ==========================================================
# Exam Type
# ==========================================================

class ExamType(models.Model):
    """
    Defines the type of examination.
    Examples:
        - Quiz
        - Assignment
        - CAT
        - Midterm
        - Final Examination
        - Practical
    """

    exam_type_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    code = models.CharField(
        max_length=20,
        unique=True,
    )

    description = models.TextField(
        blank=True,
    )

    weight_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=100.00,
        help_text="Contribution to final grade",
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


# ==========================================================
# Examination
# ==========================================================

class Exam(models.Model):

    class ExamStatus(models.TextChoices):
        DRAFT = "Draft", "Draft"
        SCHEDULED = "Scheduled", "Scheduled"
        ONGOING = "Ongoing", "Ongoing"
        COMPLETED = "Completed", "Completed"
        PUBLISHED = "Published", "Published"
        CLOSED = "Closed", "Closed"

    exam_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    exam_name = models.CharField(
        max_length=200,
    )

    exam_type = models.ForeignKey(
        ExamType,
        on_delete=models.PROTECT,
        related_name="exams",
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.PROTECT,
        related_name="exams",
    )

    term = models.ForeignKey(
        Term,
        on_delete=models.PROTECT,
        related_name="exams",
    )

    start_date = models.DateField()

    end_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=ExamStatus.choices,
        default=ExamStatus.DRAFT,
    )

    description = models.TextField(
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_exams",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return self.exam_name

# ==========================================================
# Exam Schedule
# ==========================================================

class ExamSchedule(models.Model):
    """
    Defines the timetable for each subject examination.
    """

    exam_schedule_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name="exam_schedules",
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="exam_schedules",
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="exam_schedules",
    )

    section = models.ForeignKey(
        Section,
        on_delete=models.PROTECT,
        related_name="exam_schedules",
    )

    examiner = models.ForeignKey(
        Teacher,
        on_delete=models.PROTECT,
        related_name="exam_schedules",
    )

    classroom = models.ForeignKey(
        Classroom,
        on_delete=models.PROTECT,
        related_name="exam_schedules",
    )

    exam_date = models.DateField()

    start_time = models.TimeField()

    end_time = models.TimeField()

    total_marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=100,
    )

    passing_marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=40,
    )

    instructions = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "exam_date",
            "start_time",
        ]

        unique_together = (
            "exam",
            "subject",
            "school_class",
            "section",
        )

    def __str__(self):
        return (
            f"{self.exam} - "
            f"{self.subject} "
            f"({self.school_class}-{self.section})"
        )


# ==========================================================
# Grade Scale
# ==========================================================

class GradeScale(models.Model):
    """
    Defines grading rules.
    """

    grade_scale_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    grade = models.CharField(
        max_length=5,
        unique=True,
    )

    minimum_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
    )

    maximum_score = models.DecimalField(
        max_digits=5,
        decimal_places=2,
    )

    grade_point = models.DecimalField(
        max_digits=4,
        decimal_places=2,
    )

    remarks = models.CharField(
        max_length=100,
    )

    is_pass = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "-minimum_score",
        ]

    def __str__(self):
        return (
            f"{self.grade} "
            f"({self.minimum_score}-{self.maximum_score})"
        )

# ==========================================================
# Student Mark
# ==========================================================

class StudentMark(models.Model):
    """
    Stores marks obtained by each student for a scheduled exam.
    """

    student_mark_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    exam_schedule = models.ForeignKey(
        ExamSchedule,
        on_delete=models.CASCADE,
        related_name="student_marks",
    )

    enrollment = models.ForeignKey(
        StudentEnrollment,
        on_delete=models.CASCADE,
        related_name="student_marks",
    )

    marks_obtained = models.DecimalField(
        max_digits=6,
        decimal_places=2,
    )

    total_marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
    )

    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    grade = models.ForeignKey(
        GradeScale,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="student_marks",
    )

    remarks = models.TextField(
        blank=True,
    )

    entered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="entered_student_marks",
    )

    verified = models.BooleanField(
        default=False,
    )

    verified_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_student_marks",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "enrollment",
        ]

        unique_together = (
            "exam_schedule",
            "enrollment",
        )
    def clean(self):
         if self.marks_obtained < 0:
          raise ValidationError(
            "Marks obtained cannot be negative."
        )

         if self.total_marks <= 0:
           raise ValidationError(
            "Total marks must be greater than zero."
        )

         if self.marks_obtained > self.total_marks:
           raise ValidationError(
            "Marks obtained cannot exceed total marks."
        )


def save(self, *args, **kwargs):
    self.clean()

    self.percentage = (
        self.marks_obtained / self.total_marks
    ) * 100

    self.grade = GradeScale.objects.filter(
        minimum_score__lte=self.percentage,
        maximum_score__gte=self.percentage,
    ).first()

    super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"{self.enrollment.student} - "
            f"{self.exam_schedule.subject}"
        )


# ==========================================================
# Report Card
# ==========================================================

class ReportCard(models.Model):
    """
    Overall examination result for one student.
    """

    report_card_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    enrollment = models.ForeignKey(
        StudentEnrollment,
        on_delete=models.CASCADE,
        related_name="report_cards",
    )

    exam = models.ForeignKey(
        Exam,
        on_delete=models.CASCADE,
        related_name="report_cards",
    )

    total_marks = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=0,
    )

    average_marks = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        default=0,
    )

    gpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=0,
    )

    overall_grade = models.ForeignKey(
        GradeScale,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="report_cards",
    )

    class_rank = models.PositiveIntegerField(
        null=True,
        blank=True,
    )

    remarks = models.TextField(
        blank=True,
    )

    generated_at = models.DateTimeField(
        auto_now_add=True,
    )

    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="generated_report_cards",
    )

    class Meta:
        ordering = [
            "class_rank",
            "-average_marks",
        ]

        unique_together = (
            "enrollment",
            "exam",
        )
@property
def passed(self):
    return (
        self.overall_grade.is_pass
        if self.overall_grade
        else False
    )


@property
def failed(self):
    return not self.passed

    def __str__(self):
        return (
            f"{self.enrollment.student} - "
            f"{self.exam}"
        )
# ==========================================================
# Result Publication
# ==========================================================

class ResultPublication(models.Model):
    """
    Controls when examination results become visible to students.
    """

    publication_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    exam = models.OneToOneField(
        Exam,
        on_delete=models.CASCADE,
        related_name="result_publication",
    )

    publication_date = models.DateTimeField()

    is_published = models.BooleanField(
        default=False,
    )

    published_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="published_results",
    )

    remarks = models.TextField(
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "-publication_date",
        ]

    def __str__(self):
        return f"{self.exam} Results"


