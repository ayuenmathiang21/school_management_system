import uuid

from django.conf import settings
from django.db import models

from academics.models import (
    AcademicYear,
    SchoolClass,
    Section,
    Subject,
    Term,
    Timetable,
    StudentEnrollment,
)

from teachers.models import Teacher


# ==========================================================
# Attendance Session
# ==========================================================

class AttendanceSession(models.Model):
    """
    Represents one attendance-taking session for a class.
    """

    session_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    timetable = models.ForeignKey(
        Timetable,
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
    )

    attendance_date = models.DateField()

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
    )

    section = models.ForeignKey(
        Section,
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
    )

    subject = models.ForeignKey(
        Subject,
        on_delete=models.PROTECT,
        related_name="attendance_sessions",
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.PROTECT,
    )

    term = models.ForeignKey(
        Term,
        on_delete=models.PROTECT,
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
        ordering = ["-attendance_date"]

        unique_together = (
            "attendance_date",
            "timetable",
        )

    def __str__(self):
        return f"{self.attendance_date} - {self.school_class} {self.section}"


# ==========================================================
# Student Attendance
# ==========================================================

class AttendanceRecord(models.Model):

    class AttendanceStatus(models.TextChoices):
        PRESENT = "Present", "Present"
        ABSENT = "Absent", "Absent"
        LATE = "Late", "Late"
        EXCUSED = "Excused", "Excused"

    attendance_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    session = models.ForeignKey(
        AttendanceSession,
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )

    enrollment = models.ForeignKey(
        StudentEnrollment,
        on_delete=models.CASCADE,
        related_name="attendance_records",
    )

    status = models.CharField(
        max_length=20,
        choices=AttendanceStatus.choices,
        default=AttendanceStatus.PRESENT,
    )

    arrival_time = models.TimeField(
        null=True,
        blank=True,
    )

    departure_time = models.TimeField(
        null=True,
        blank=True,
    )

    remarks = models.TextField(
        blank=True,
    )

    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="recorded_attendance",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["enrollment"]

        unique_together = (
            "session",
            "enrollment",
        )

    def __str__(self):
        return f"{self.enrollment.student} - {self.status}"


# ==========================================================
# Teacher Attendance
# ==========================================================

class TeacherAttendance(models.Model):

    class AttendanceStatus(models.TextChoices):
        PRESENT = "Present", "Present"
        ABSENT = "Absent", "Absent"
        LATE = "Late", "Late"
        LEAVE = "Leave", "Leave"

    attendance_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="attendance",
    )

    attendance_date = models.DateField()

    status = models.CharField(
        max_length=20,
        choices=AttendanceStatus.choices,
        default=AttendanceStatus.PRESENT,
    )

    check_in = models.TimeField(
        null=True,
        blank=True,
    )

    check_out = models.TimeField(
        null=True,
        blank=True,
    )

    remarks = models.TextField(
        blank=True,
    )

    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="teacher_attendance_records",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-attendance_date"]

        unique_together = (
            "teacher",
            "attendance_date",
        )

    def __str__(self):
        return f"{self.teacher} - {self.attendance_date}"


# ==========================================================
# Attendance Summary (Optional)
# ==========================================================

class AttendanceSummary(models.Model):

    summary_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    enrollment = models.ForeignKey(
        StudentEnrollment,
        on_delete=models.CASCADE,
        related_name="attendance_summaries",
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE,
    )

    term = models.ForeignKey(
        Term,
        on_delete=models.CASCADE,
    )

    total_days = models.PositiveIntegerField(default=0)
    present_days = models.PositiveIntegerField(default=0)
    absent_days = models.PositiveIntegerField(default=0)
    late_days = models.PositiveIntegerField(default=0)
    excused_days = models.PositiveIntegerField(default=0)

    attendance_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )

    class Meta:
        unique_together = (
            "enrollment",
            "academic_year",
            "term",
        )

    def __str__(self):
        return f"{self.enrollment.student} - {self.attendance_percentage}%"