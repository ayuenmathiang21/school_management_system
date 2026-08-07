from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import (
    User,
    Role,
    Permission,
    RolePermission,
    UserRole,
    AuditLog,
    UserSession,
    LoginAttempt,
    PasswordHistory,
    Notification,
    SystemSetting,
    EmailTemplate,
    SMSProvider,
    FileAttachment,
    ActivityLog,
    APIKey,
    BackupHistory,
    SystemAnnouncement,
    UserPreference,
)


# ==========================================================
# USER
# ==========================================================

@admin.register(User)
class UserAdmin(DjangoUserAdmin):

    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "employee_number",
        "gender",
        "is_active",
        "is_staff",
        "is_superuser",
        "is_locked",
        "created_at",
    )

    list_filter = (
        "is_active",
        "is_staff",
        "is_superuser",
        "is_locked",
        "gender",
        "email_verified",
        "phone_verified",
        "must_change_password",
    )

    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
        "employee_number",
        "phone",
    )

    ordering = ("username",)

    readonly_fields = (
        "last_login",
        "date_joined",
        "last_password_change",
        "created_at",
        "updated_at",
    )

    fieldsets = DjangoUserAdmin.fieldsets + (
        (
            "Additional Information",
            {
                "fields": (
                    "phone",
                    "gender",
                    "date_of_birth",
                    "profile_photo",
                    "employee_number",
                )
            },
        ),
        (
            "Security",
            {
                "fields": (
                    "last_password_change",
                    "email_verified",
                    "phone_verified",
                    "must_change_password",
                    "is_locked",
                    "failed_login_attempts",
                )
            },
        ),
        (
            "System Information",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    add_fieldsets = DjangoUserAdmin.add_fieldsets + (
        (
            "Additional Information",
            {
                "fields": (
                    "email",
                    "first_name",
                    "last_name",
                    "phone",
                    "gender",
                    "date_of_birth",
                    "employee_number",
                )
            },
        ),
    )


# ==========================================================
# ROLE
# ==========================================================

@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "code",
        "is_system",
        "is_active",
        "created_at",
        "updated_at",
    )

    list_filter = (
        "is_system",
        "is_active",
    )

    search_fields = (
        "name",
        "code",
        "description",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = ("name",)


# ==========================================================
# PERMISSION
# ==========================================================

@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "code",
        "module",
        "is_active",
        "created_at",
        "updated_at",
    )

    list_filter = (
        "module",
        "is_active",
    )

    search_fields = (
        "name",
        "code",
        "module",
        "description",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = (
        "module",
        "name",
    )


# ==========================================================
# ROLE PERMISSION
# ==========================================================

@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):

    list_display = (
        "role",
        "permission",
        "created_at",
    )

    list_filter = (
        "role",
        "permission",
    )

    search_fields = (
        "role__name",
        "role__code",
        "permission__name",
        "permission__code",
    )

    autocomplete_fields = (
        "role",
        "permission",
    )

    readonly_fields = (
        "created_at",
    )


# ==========================================================
# USER ROLE
# ==========================================================

@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "role",
        "assigned_by",
        "assigned_at",
        "is_active",
    )

    list_filter = (
        "role",
        "is_active",
        "assigned_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "role__name",
        "role__code",
        "assigned_by__username",
    )

    autocomplete_fields = (
        "user",
        "role",
        "assigned_by",
    )

    readonly_fields = (
        "assigned_at",
    )


# ==========================================================
# AUDIT LOG
# ==========================================================

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "action",
        "module",
        "timestamp",
        "object_id",
    )

    list_filter = (
        "action",
        "module",
        "timestamp",
    )

    search_fields = (
        "user__username",
        "user__email",
        "module",
        "description",
        "object_id",
        "ip_address",
    )

    autocomplete_fields = (
        "user",
    )

    readonly_fields = (
        "timestamp",
    )

    ordering = (
        "-timestamp",
    )


# ==========================================================
# USER SESSION
# ==========================================================

@admin.register(UserSession)
class UserSessionAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "ip_address",
        "browser",
        "operating_system",
        "device",
        "login_time",
        "last_activity",
        "is_active",
    )

    list_filter = (
        "is_active",
        "login_time",
        "logout_time",
    )

    search_fields = (
        "user__username",
        "user__email",
        "session_key",
        "ip_address",
        "browser",
        "operating_system",
        "device",
    )

    autocomplete_fields = (
        "user",
    )

    readonly_fields = (
        "login_time",
        "logout_time",
        "last_activity",
    )

    ordering = (
        "-login_time",
    )


# ==========================================================
# LOGIN ATTEMPT
# ==========================================================

@admin.register(LoginAttempt)
class LoginAttemptAdmin(admin.ModelAdmin):

    list_display = (
        "username",
        "ip_address",
        "success",
        "failure_reason",
        "attempt_time",
    )

    list_filter = (
        "success",
        "attempt_time",
    )

    search_fields = (
        "username",
        "ip_address",
        "browser",
        "operating_system",
        "failure_reason",
    )

    readonly_fields = (
        "attempt_time",
    )

    ordering = (
        "-attempt_time",
    )


# ==========================================================
# PASSWORD HISTORY
# ==========================================================

@admin.register(PasswordHistory)
class PasswordHistoryAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "changed_at",
    )

    list_filter = (
        "changed_at",
    )

    search_fields = (
        "user__username",
        "user__email",
    )

    autocomplete_fields = (
        "user",
    )

    readonly_fields = (
        "changed_at",
    )

    ordering = (
        "-changed_at",
    )


# ==========================================================
# NOTIFICATION
# ==========================================================

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "recipient",
        "priority",
        "is_read",
        "created_at",
        "read_at",
    )

    list_filter = (
        "priority",
        "is_read",
        "created_at",
    )

    search_fields = (
        "title",
        "message",
        "recipient__username",
        "recipient__email",
    )

    autocomplete_fields = (
        "recipient",
    )

    readonly_fields = (
        "created_at",
        "read_at",
    )

    ordering = (
        "-created_at",
    )


# ==========================================================
# SYSTEM SETTING
# ==========================================================

@admin.register(SystemSetting)
class SystemSettingAdmin(admin.ModelAdmin):

    list_display = (
        "school_name",
        "school_code",
        "email",
        "phone",
        "currency",
        "academic_year",
        "is_active",
        "updated_at",
    )

    list_filter = (
        "is_active",
        "currency",
    )

    search_fields = (
        "school_name",
        "school_code",
        "email",
        "phone",
        "city",
        "country",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = (
        "school_name",
    )


# ==========================================================
# EMAIL TEMPLATE
# ==========================================================

@admin.register(EmailTemplate)
class EmailTemplateAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "subject",
        "is_active",
        "created_at",
        "updated_at",
    )

    list_filter = (
        "is_active",
        "created_at",
    )

    search_fields = (
        "name",
        "subject",
        "body",
        "description",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = (
        "name",
    )


# ==========================================================
# SMS PROVIDER
# ==========================================================

@admin.register(SMSProvider)
class SMSProviderAdmin(admin.ModelAdmin):

    list_display = (
        "provider",
        "sender_id",
        "is_default",
        "is_active",
        "created_at",
        "updated_at",
    )

    list_filter = (
        "provider",
        "is_default",
        "is_active",
    )

    search_fields = (
        "provider",
        "sender_id",
        "base_url",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    ordering = (
        "provider",
    )


# ==========================================================
# FILE ATTACHMENT
# ==========================================================

@admin.register(FileAttachment)
class FileAttachmentAdmin(admin.ModelAdmin):

    list_display = (
        "file_name",
        "file_type",
        "file_size",
        "uploaded_by",
        "uploaded_at",
    )

    list_filter = (
        "file_type",
        "uploaded_at",
    )

    search_fields = (
        "file_name",
        "file_type",
        "description",
        "uploaded_by__username",
        "uploaded_by__email",
    )

    autocomplete_fields = (
        "uploaded_by",
    )

    readonly_fields = (
        "uploaded_at",
    )

    ordering = (
        "-uploaded_at",
    )


# ==========================================================
# ACTIVITY LOG
# ==========================================================

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "module",
        "action",
        "object_type",
        "object_id",
        "created_at",
    )

    list_filter = (
        "module",
        "action",
        "created_at",
    )

    search_fields = (
        "user__username",
        "user__email",
        "module",
        "action",
        "description",
        "object_type",
        "object_id",
    )

    autocomplete_fields = (
        "user",
    )

    readonly_fields = (
        "created_at",
    )

    ordering = (
        "-created_at",
    )


# ==========================================================
# API KEY
# ==========================================================

@admin.register(APIKey)
class APIKeyAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "service",
        "endpoint",
        "is_active",
        "created_at",
        "updated_at",
        "masked_key_display",
    )

    list_filter = (
        "service",
        "is_active",
        "created_at",
    )

    search_fields = (
        "name",
        "service",
        "endpoint",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "masked_key_display",
    )

    ordering = (
        "name",
    )

    @admin.display(description="API Key")
    def masked_key_display(self, obj):
        return obj.masked_key()


# ==========================================================
# BACKUP HISTORY
# ==========================================================

@admin.register(BackupHistory)
class BackupHistoryAdmin(admin.ModelAdmin):

    list_display = (
        "file_name",
        "backup_type",
        "file_size",
        "status",
        "created_by",
        "created_at",
    )

    list_filter = (
        "backup_type",
        "status",
        "created_at",
    )

    search_fields = (
        "file_name",
        "file_path",
        "status",
        "created_by__username",
    )

    autocomplete_fields = (
        "created_by",
    )

    readonly_fields = (
        "created_at",
    )

    ordering = (
        "-created_at",
    )


# ==========================================================
# SYSTEM ANNOUNCEMENT
# ==========================================================

@admin.register(SystemAnnouncement)
class SystemAnnouncementAdmin(admin.ModelAdmin):

    list_display = (
        "title",
        "start_date",
        "end_date",
        "is_active",
        "created_by",
        "created_at",
    )

    list_filter = (
        "is_active",
        "start_date",
        "end_date",
    )

    search_fields = (
        "title",
        "message",
        "created_by__username",
    )

    autocomplete_fields = (
        "created_by",
    )

    readonly_fields = (
        "created_at",
    )

    ordering = (
        "-start_date",
    )


# ==========================================================
# USER PREFERENCE
# ==========================================================

@admin.register(UserPreference)
class UserPreferenceAdmin(admin.ModelAdmin):

    list_display = (
        "user",
        "language",
        "theme",
        "timezone",
        "email_notifications",
        "sms_notifications",
        "push_notifications",
        "updated_at",
    )

    list_filter = (
        "theme",
        "language",
        "email_notifications",
        "sms_notifications",
        "push_notifications",
    )

    search_fields = (
        "user__username",
        "user__email",
    )

    autocomplete_fields = (
        "user",
    )

    readonly_fields = (
        "updated_at",
    )

    ordering = (
        "user__username",
    )