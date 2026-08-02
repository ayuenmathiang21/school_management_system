from django.contrib import admin

from .models import (
    Student,
    Parent,
    StudentParent,
    StudentMedicalRecord,
    StudentDocument,
    EmergencyContact,
    StudentStatusHistory,
)


# ==========================================================
# Inline Models
# ==========================================================

class StudentParentInline(admin.TabularInline):
    model = StudentParent
    extra = 1


class StudentDocumentInline(admin.TabularInline):
    model = StudentDocument
    extra = 0


class EmergencyContactInline(admin.TabularInline):
    model = EmergencyContact
    extra = 0


class StudentStatusHistoryInline(admin.TabularInline):
    model = StudentStatusHistory
    extra = 0
    readonly_fields = ("created_at",)


# ==========================================================
# Student Admin
# ==========================================================

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = (
        "admission_number",
        "first_name",
        "last_name",
        "gender",
        "phone_number",
        "current_status",
        "admission_date",
    )

    list_filter = (
        "gender",
        "current_status",
        "admission_date",
    )

    search_fields = (
        "admission_number",
        "first_name",
        "last_name",
        "email",
        "phone_number",
    )

    ordering = ("admission_number",)

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    inlines = [
        StudentParentInline,
        StudentDocumentInline,
        EmergencyContactInline,
        StudentStatusHistoryInline,
    ]


# ==========================================================
# Parent Admin
# ==========================================================

@admin.register(Parent)
class ParentAdmin(admin.ModelAdmin):
    list_display = (
        "first_name",
        "last_name",
        "relationship",
        "phone_number",
        "email",
        "emergency_contact",
    )

    list_filter = (
        "relationship",
        "gender",
        "emergency_contact",
    )

    search_fields = (
        "first_name",
        "last_name",
        "phone_number",
        "email",
        "national_id",
    )


# ==========================================================
# Student Parent
# ==========================================================

@admin.register(StudentParent)
class StudentParentAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "parent",
        "relationship",
        "is_primary",
        "lives_with_student",
    )

    list_filter = (
        "relationship",
        "is_primary",
        "lives_with_student",
    )

    search_fields = (
        "student__admission_number",
        "student__first_name",
        "student__last_name",
        "parent__first_name",
        "parent__last_name",
    )


# ==========================================================
# Medical Record
# ==========================================================

@admin.register(StudentMedicalRecord)
class StudentMedicalRecordAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "blood_group",
        "doctor_name",
        "doctor_phone",
    )

    search_fields = (
        "student__admission_number",
        "student__first_name",
        "student__last_name",
    )


# ==========================================================
# Student Documents
# ==========================================================

@admin.register(StudentDocument)
class StudentDocumentAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "document_name",
        "document_type",
        "uploaded_at",
    )

    list_filter = (
        "document_type",
    )

    search_fields = (
        "student__admission_number",
        "student__first_name",
        "student__last_name",
        "document_name",
    )


# ==========================================================
# Emergency Contact
# ==========================================================

@admin.register(EmergencyContact)
class EmergencyContactAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "full_name",
        "relationship",
        "phone_number",
    )

    search_fields = (
        "student__admission_number",
        "student__first_name",
        "student__last_name",
        "full_name",
    )


# ==========================================================
# Student Status History
# ==========================================================

@admin.register(StudentStatusHistory)
class StudentStatusHistoryAdmin(admin.ModelAdmin):
    list_display = (
        "student",
        "status",
        "effective_date",
        "changed_by",
    )

    list_filter = (
        "status",
        "effective_date",
    )

    search_fields = (
        "student__admission_number",
        "student__first_name",
        "student__last_name",
    )

    readonly_fields = (
        "created_at",
    )