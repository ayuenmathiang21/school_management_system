from django.contrib import admin

from .models import (
    ExamType,
    Exam,
    ExamSchedule,
    GradeScale,
    StudentMark,
    ReportCard,
    ResultPublication,
)


# ==========================================================
# Exam Type
# ==========================================================

@admin.register(ExamType)
class ExamTypeAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "code",
        "weight_percentage",
        "is_active",
        "created_at",
    )

    list_filter = (
        "is_active",
    )

    search_fields = (
        "name",
        "code",
    )

    ordering = (
        "name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


# ==========================================================
# Examination
# ==========================================================

@admin.register(Exam)
class ExamAdmin(admin.ModelAdmin):

    list_display = (
        "exam_name",
        "exam_type",
        "academic_year",
        "term",
        "start_date",
        "end_date",
        "status",
    )

    list_filter = (
        "status",
        "exam_type",
        "academic_year",
        "term",
    )

    search_fields = (
        "exam_name",
    )

    ordering = (
        "-start_date",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


# ==========================================================
# Exam Schedule
# ==========================================================

@admin.register(ExamSchedule)
class ExamScheduleAdmin(admin.ModelAdmin):

    list_display = (
        "exam",
        "subject",
        "school_class",
        "section",
        "examiner",
        "exam_date",
        "start_time",
        "end_time",
    )

    list_filter = (
        "exam",
        "subject",
        "school_class",
        "section",
        "exam_date",
    )

    search_fields = (
        "subject__subject_name",
        "exam__exam_name",
        "examiner__first_name",
        "examiner__last_name",
    )

    ordering = (
        "exam_date",
        "start_time",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


# ==========================================================
# Grade Scale
# ==========================================================

@admin.register(GradeScale)
class GradeScaleAdmin(admin.ModelAdmin):

    list_display = (
        "grade",
        "minimum_score",
        "maximum_score",
        "grade_point",
        "is_pass",
    )

    list_filter = (
        "is_pass",
    )

    search_fields = (
        "grade",
    )

    ordering = (
        "-minimum_score",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


# ==========================================================
# Student Marks
# ==========================================================

@admin.register(StudentMark)
class StudentMarkAdmin(admin.ModelAdmin):

    list_display = (
        "enrollment",
        "exam_schedule",
        "marks_obtained",
        "total_marks",
        "percentage",
        "grade",
        "verified",
    )

    list_filter = (
        "verified",
        "grade",
        "exam_schedule__exam",
    )

    search_fields = (
        "enrollment__student__first_name",
        "enrollment__student__last_name",
        "exam_schedule__subject__subject_name",
    )

    ordering = (
        "enrollment",
    )

    readonly_fields = (
        "percentage",
        "created_at",
        "updated_at",
    )


# ==========================================================
# Report Cards
# ==========================================================

@admin.register(ReportCard)
class ReportCardAdmin(admin.ModelAdmin):

    list_display = (
        "enrollment",
        "exam",
        "average_marks",
        "gpa",
        "overall_grade",
        "class_rank",
    )

    list_filter = (
        "exam",
        "overall_grade",
    )

    search_fields = (
        "enrollment__student__first_name",
        "enrollment__student__last_name",
    )

    ordering = (
        "class_rank",
    )

    readonly_fields = (
        "generated_at",
    )


# ==========================================================
# Result Publication
# ==========================================================

@admin.register(ResultPublication)
class ResultPublicationAdmin(admin.ModelAdmin):

    list_display = (
        "exam",
        "publication_date",
        "is_published",
        "published_by",
    )

    list_filter = (
        "is_published",
    )

    search_fields = (
        "exam__exam_name",
    )

    ordering = (
        "-publication_date",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )