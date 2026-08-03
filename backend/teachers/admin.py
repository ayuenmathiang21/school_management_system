from django.contrib import admin

from .models import (
    Teacher,
    TeacherQualification,
    TeacherExperience,
    TeacherDocument,
    TeacherEmergencyContact,
    TeacherStatusHistory,
)


# ==========================================================
# Inline Models
# ==========================================================

class TeacherQualificationInline(admin.TabularInline):
    model = TeacherQualification
    extra = 1


class TeacherExperienceInline(admin.TabularInline):
    model = TeacherExperience
    extra = 1


class TeacherDocumentInline(admin.TabularInline):
    model = TeacherDocument
    extra = 0


class TeacherEmergencyContactInline(admin.TabularInline):
    model = TeacherEmergencyContact
    extra = 0


class TeacherStatusHistoryInline(admin.TabularInline):
    model = TeacherStatusHistory
    extra = 0
    readonly_fields = ("created_at",)


# ==========================================================
# Teacher Admin
# ==========================================================

@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = (
        "employee_number",
        "first_name",
        "last_name",
        "designation",
        "department",
        "employment_type",
        "status",
        "employment_date",
    )

    list_filter = (
        "gender",
        "employment_type",
        "status",
        "department",
    )

    search_fields = (
        "employee_number",
        "first_name",
        "last_name",
        "email",
        "phone_number",
        "national_id",
    )

    ordering = ("employee_number",)

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = [
        TeacherQualificationInline,
        TeacherExperienceInline,
        TeacherDocumentInline,
        TeacherEmergencyContactInline,
        TeacherStatusHistoryInline,
    ]


# ==========================================================
# Teacher Qualification
# ==========================================================

@admin.register(TeacherQualification)
class TeacherQualificationAdmin(admin.ModelAdmin):
    list_display = (
        "teacher",
        "qualification",
        "institution",
        "specialization",
        "graduation_year",
    )

    list_filter = (
        "graduation_year",
    )

    search_fields = (
        "teacher__employee_number",
        "teacher__first_name",
        "teacher__last_name",
        "qualification",
        "institution",
    )


# ==========================================================
# Teacher Experience
# ==========================================================

@admin.register(TeacherExperience)
class TeacherExperienceAdmin(admin.ModelAdmin):
    list_display = (
        "teacher",
        "employer",
        "position",
        "start_date",
        "end_date",
    )

    search_fields = (
        "teacher__employee_number",
        "teacher__first_name",
        "teacher__last_name",
        "employer",
        "position",
    )


# ==========================================================
# Teacher Documents
# ==========================================================

@admin.register(TeacherDocument)
class TeacherDocumentAdmin(admin.ModelAdmin):
    list_display = (
        "teacher",
        "document_name",
        "document_type",
        "uploaded_at",
    )

    list_filter = (
        "document_type",
    )

    search_fields = (
        "teacher__employee_number",
        "teacher__first_name",
        "teacher__last_name",
        "document_name",
    )


# ==========================================================
# Teacher Emergency Contacts
# ==========================================================

@admin.register(TeacherEmergencyContact)
class TeacherEmergencyContactAdmin(admin.ModelAdmin):
    list_display = (
        "teacher",
        "full_name",
        "relationship",
        "phone_number",
    )

    search_fields = (
        "teacher__employee_number",
        "teacher__first_name",
        "teacher__last_name",
        "full_name",
        "phone_number",
    )


# ==========================================================
# Teacher Status History
# ==========================================================

@admin.register(TeacherStatusHistory)
class TeacherStatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "teacher",
        "status",
        "effective_date",
        "changed_by",
    )

    list_filter = (
        "status",
        "effective_date",
    )

    search_fields = (
        "teacher__employee_number",
        "teacher__first_name",
        "teacher__last_name",
    )

    readonly_fields = (
        "created_at",
    )