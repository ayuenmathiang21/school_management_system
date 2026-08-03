from django.contrib import admin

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


# ==========================================================
# Department
# ==========================================================

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = (
        "department_name",
        "department_code",
        "created_at",
    )

    search_fields = (
        "department_name",
        "department_code",
    )

    ordering = ("department_name",)

    readonly_fields = (
        "created_at",
        "updated_at",
    )


# ==========================================================
# Academic Year
# ==========================================================

@admin.register(AcademicYear)
class AcademicYearAdmin(admin.ModelAdmin):
    list_display = (
        "year_name",
        "start_date",
        "end_date",
        "is_current",
    )

    list_filter = (
        "is_current",
    )

    ordering = (
        "-start_date",
    )

    search_fields = (
        "year_name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


# ==========================================================
# Term
# ==========================================================

@admin.register(Term)
class TermAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "academic_year",
        "start_date",
        "end_date",
    )

    list_filter = (
        "academic_year",
    )

    search_fields = (
        "name",
    )

    ordering = (
        "start_date",
    )


# ==========================================================
# Classroom
# ==========================================================

@admin.register(Classroom)
class ClassroomAdmin(admin.ModelAdmin):
    list_display = (
        "room_number",
        "building",
        "capacity",
    )

    search_fields = (
        "room_number",
        "building",
    )

    list_filter = (
        "building",
    )

    ordering = (
        "room_number",
    )


# ==========================================================
# School Class
# ==========================================================

@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = (
        "class_name",
        "class_code",
        "department",
    )

    search_fields = (
        "class_name",
        "class_code",
    )

    list_filter = (
        "department",
    )

    ordering = (
        "class_name",
    )


# ==========================================================
# Section
# ==========================================================

@admin.register(Section)
class SectionAdmin(admin.ModelAdmin):
    list_display = (
        "section_name",
        "school_class",
        "classroom",
        "capacity",
    )

    search_fields = (
        "section_name",
    )

    list_filter = (
        "school_class",
    )

    ordering = (
        "school_class",
        "section_name",
    )


# ==========================================================
# Subject Category
# ==========================================================

@admin.register(SubjectCategory)
class SubjectCategoryAdmin(admin.ModelAdmin):
    list_display = (
        "category_name",
    )

    search_fields = (
        "category_name",
    )

    ordering = (
        "category_name",
    )


# ==========================================================
# Subject
# ==========================================================

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = (
        "subject_name",
        "subject_code",
        "department",
        "category",
    )

    search_fields = (
        "subject_name",
        "subject_code",
    )

    list_filter = (
        "department",
        "category",
    )

    ordering = (
        "subject_name",
    )


# ==========================================================
# Teacher Subject Assignment
# ==========================================================

@admin.register(TeacherSubjectAssignment)
class TeacherSubjectAssignmentAdmin(admin.ModelAdmin):
    list_display = (
        "teacher",
        "subject",
        "school_class",
        "section",
        "academic_year",
        "term",
    )

    list_filter = (
        "academic_year",
        "term",
        "school_class",
    )

    search_fields = (
        "teacher__first_name",
        "teacher__last_name",
        "subject__subject_name",
    )

    ordering = (
        "teacher",
    )


# ==========================================================
# Class Teacher Assignment
# ==========================================================

@admin.register(ClassTeacherAssignment)
class ClassTeacherAssignmentAdmin(admin.ModelAdmin):
    list_display = (
        "teacher",
        "school_class",
        "section",
        "academic_year",
        "term",
    )

    list_filter = (
        "academic_year",
        "term",
    )

    search_fields = (
        "teacher__first_name",
        "teacher__last_name",
    )


# ==========================================================
# Student Enrollment
# ==========================================================

@admin.register(StudentEnrollment)
class StudentEnrollmentAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "school_class",
        "section",
        "academic_year",
        "status",
    )

    list_filter = (
        "academic_year",
        "status",
    )

    search_fields = (
        "student__first_name",
        "student__last_name",
        "student__student_number",  # Change if your field has a different name
    )

    ordering = (
        "student",
    )


# ==========================================================
# Student Promotion
# ==========================================================

@admin.register(StudentPromotion)
class StudentPromotionAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "from_class",
        "to_class",
        "academic_year",
        "promoted_date",
    )

    list_filter = (
        "academic_year",
    )

    search_fields = (
        "student__first_name",
        "student__last_name",
    )

    ordering = (
        "-promoted_date",
    )


# ==========================================================
# Timetable
# ==========================================================

@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = (
        "school_class",
        "section",
        "subject",
        "teacher",
        "weekday",
        "start_time",
        "end_time",
        "classroom",
    )

    list_filter = (
        "academic_year",
        "term",
        "weekday",
    )

    search_fields = (
        "subject__subject_name",
        "teacher__first_name",
        "teacher__last_name",
    )

    ordering = (
        "weekday",
        "start_time",
    )