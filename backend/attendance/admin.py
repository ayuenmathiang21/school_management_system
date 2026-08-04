from django.contrib import admin

from .models import (
    AttendanceSession,
    AttendanceRecord,
    TeacherAttendance,
    AttendanceSummary,
)


# ==========================================================
# Attendance Session
# ==========================================================

@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):

    list_display = (
        "attendance_date",
        "school_class",
        "section",
        "subject",
        "teacher",
        "academic_year",
        "term",
    )

    list_filter = (
        "attendance_date",
        "academic_year",
        "term",
        "school_class",
        "section",
        "subject",
    )

    search_fields = (
        "teacher__first_name",
        "teacher__last_name",
        "subject__subject_name",
        "school_class__class_name",
        "section__section_name",
    )

    ordering = (
        "-attendance_date",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


# ==========================================================
# Attendance Record
# ==========================================================

@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):

    list_display = (
        "session",
        "enrollment",
        "status",
        "arrival_time",
        "departure_time",
        "recorded_by",
    )

    list_filter = (
        "status",
        "session__attendance_date",
    )

    search_fields = (
        "enrollment__student__first_name",
        "enrollment__student__last_name",
    )

    ordering = (
        "session",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


# ==========================================================
# Teacher Attendance
# ==========================================================

@admin.register(TeacherAttendance)
class TeacherAttendanceAdmin(admin.ModelAdmin):

    list_display = (
        "teacher",
        "attendance_date",
        "status",
        "check_in",
        "check_out",
    )

    list_filter = (
        "status",
        "attendance_date",
    )

    search_fields = (
        "teacher__first_name",
        "teacher__last_name",
        "teacher__employee_id",
    )

    ordering = (
        "-attendance_date",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


# ==========================================================
# Attendance Summary
# ==========================================================

@admin.register(AttendanceSummary)
class AttendanceSummaryAdmin(admin.ModelAdmin):

    list_display = (
        "enrollment",
        "academic_year",
        "term",
        "present_days",
        "absent_days",
        "late_days",
        "excused_days",
        "attendance_percentage",
    )

    list_filter = (
        "academic_year",
        "term",
    )

    search_fields = (
        "enrollment__student__first_name",
        "enrollment__student__last_name",
    )

    ordering = (
        "-attendance_percentage",
    )