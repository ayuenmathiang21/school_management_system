import uuid

from django.db import models
from students.models import Student
from teachers.models import Teacher



# ==========================================================
# Department
# ==========================================================

class Department(models.Model):
    department_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    department_name = models.CharField(
        max_length=100,
        unique=True
    )

    department_code = models.CharField(
        max_length=20,
        unique=True
    )

    description = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["department_name"]

    def __str__(self):
        return self.department_name


# ==========================================================
# Academic Year
# ==========================================================

class AcademicYear(models.Model):
    academic_year_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    year_name = models.CharField(
        max_length=20,
        unique=True
    )

    start_date = models.DateField()
    end_date = models.DateField()

    is_current = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-start_date"]

    def __str__(self):
        return self.year_name


# ==========================================================
# Term
# ==========================================================

class Term(models.Model):
    class TermType(models.TextChoices):
        TERM_ONE = "Term One", "Term One"
        TERM_TWO = "Term Two", "Term Two"
        TERM_THREE = "Term Three", "Term Three"

    term_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE,
        related_name="terms"
    )

    name = models.CharField(
        max_length=30,
        choices=TermType.choices
    )

    start_date = models.DateField()
    end_date = models.DateField()

    class Meta:
        unique_together = ("academic_year", "name")
        ordering = ["start_date"]

    def __str__(self):
        return f"{self.academic_year} - {self.name}"


# ==========================================================
# Classroom
# ==========================================================

class Classroom(models.Model):
    classroom_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    room_number = models.CharField(
        max_length=30,
        unique=True
    )

    building = models.CharField(
        max_length=100,
        blank=True
    )

    capacity = models.PositiveIntegerField()

    description = models.TextField(blank=True)

    class Meta:
        ordering = ["room_number"]

    def __str__(self):
        return self.room_number


# ==========================================================
# School Class
# ==========================================================

class SchoolClass(models.Model):
    class_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    class_name = models.CharField(
        max_length=100,
        unique=True
    )

    class_code = models.CharField(
        max_length=20,
        unique=True
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="classes"
    )

    description = models.TextField(blank=True)

    class Meta:
        ordering = ["class_name"]

    def __str__(self):
        return self.class_name


# ==========================================================
# Section
# ==========================================================

class Section(models.Model):
    section_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name="sections"
    )

    section_name = models.CharField(max_length=50)

    classroom = models.ForeignKey(
        Classroom,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sections"
    )

    capacity = models.PositiveIntegerField(default=40)

    class Meta:
        unique_together = ("school_class", "section_name")
        ordering = ["school_class", "section_name"]

    def __str__(self):
        return f"{self.school_class} - {self.section_name}"


# ==========================================================
# Subject Category
# ==========================================================

class SubjectCategory(models.Model):
    category_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    category_name = models.CharField(
        max_length=100,
        unique=True
    )

    description = models.TextField(blank=True)

    class Meta:
        ordering = ["category_name"]

    def __str__(self):
        return self.category_name


# ==========================================================
# Subject
# ==========================================================

class Subject(models.Model):
    subject_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    subject_name = models.CharField(max_length=100)

    subject_code = models.CharField(
        max_length=20,
        unique=True
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="subjects"
    )

    category = models.ForeignKey(
        SubjectCategory,
        on_delete=models.SET_NULL,
        null=True,
        related_name="subjects"
    )

    description = models.TextField(blank=True)

    class Meta:
        ordering = ["subject_name"]
        unique_together = ("subject_name", "department")

    def __str__(self):
        return self.subject_name


# Class Teacher Assignment
# ==========================================================

class ClassTeacherAssignment(models.Model):
    assignment_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.PROTECT,
        related_name="class_teacher_assignments"
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="class_teacher_assignments"
    )

    section = models.ForeignKey(
        Section,
        on_delete=models.PROTECT,
        related_name="class_teacher_assignments"
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.PROTECT,
        related_name="class_teacher_assignments"
    )

    term = models.ForeignKey(
        Term,
        on_delete=models.PROTECT,
        related_name="class_teacher_assignments"
    )

    assigned_date = models.DateField()

    class Meta:
        unique_together = (
            "school_class",
            "section",
            "academic_year",
            "term"
        )

    def __str__(self):
        return f"{self.teacher} - {self.school_class} {self.section}"


# ==========================================================
# Teacher Subject Assignment
# ==========================================================

class TeacherSubjectAssignment(models.Model):
    assignment_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.PROTECT,
        related_name="subject_assignments"
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="teacher_assignments"
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="teacher_assignments"
    )

    section = models.ForeignKey(
        Section,
        on_delete=models.PROTECT,
        related_name="teacher_assignments"
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.PROTECT
    )

    term = models.ForeignKey(
        Term,
        on_delete=models.PROTECT
    )

    assigned_date = models.DateField()

    class Meta:
        unique_together = (
            "teacher",
            "subject",
            "school_class",
            "section",
            "academic_year",
            "term"
        )

    def __str__(self):
        return f"{self.teacher} - {self.subject}"


# ==========================================================
# Student Enrollment
# ==========================================================

class StudentEnrollment(models.Model):

    class EnrollmentStatus(models.TextChoices):
        ENROLLED = "Enrolled", "Enrolled"
        PROMOTED = "Promoted", "Promoted"
        TRANSFERRED = "Transferred", "Transferred"
        WITHDRAWN = "Withdrawn", "Withdrawn"
        GRADUATED = "Graduated", "Graduated"

    enrollment_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name="enrollments"
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT
    )

    section = models.ForeignKey(
        Section,
        on_delete=models.PROTECT
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.PROTECT
    )

    enrollment_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=EnrollmentStatus.choices,
        default=EnrollmentStatus.ENROLLED
    )

    class Meta:
        unique_together = (
            "student",
            "academic_year"
        )

    def __str__(self):
        return f"{self.student} - {self.academic_year}"


# ==========================================================
# Student Promotion
# ==========================================================

class StudentPromotion(models.Model):

    promotion_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.PROTECT,
        related_name="promotions"
    )

    from_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="promoted_from"
    )

    to_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="promoted_to"
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.PROTECT
    )

    promoted_date = models.DateField()

    promoted_by = models.ForeignKey(
        Teacher,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    remarks = models.TextField(blank=True)

    def __str__(self):
        return f"{self.student}"


# ==========================================================
# Timetable
# ==========================================================

class Timetable(models.Model):

    class WeekDay(models.TextChoices):
        MONDAY = "Monday", "Monday"
        TUESDAY = "Tuesday", "Tuesday"
        WEDNESDAY = "Wednesday", "Wednesday"
        THURSDAY = "Thursday", "Thursday"
        FRIDAY = "Friday", "Friday"
        SATURDAY = "Saturday", "Saturday"

    timetable_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name="timetables"
    )

    section = models.ForeignKey(
        Section,
        on_delete=models.CASCADE
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE
    )

    classroom = models.ForeignKey(
        Classroom,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE
    )

    term = models.ForeignKey(
        Term,
        on_delete=models.CASCADE
    )

    weekday = models.CharField(
        max_length=20,
        choices=WeekDay.choices
    )

    start_time = models.TimeField()

    end_time = models.TimeField()

    class Meta:
        ordering = [
            "weekday",
            "start_time"
        ]

    def __str__(self):
        return (
            f"{self.school_class} - "
            f"{self.subject} "
            f"({self.weekday})"
        )