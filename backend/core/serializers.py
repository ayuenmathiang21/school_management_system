from rest_framework import serializers

from .models import (
    User,
    Role,
    Permission,
    UserRole,
    RolePermission,
    Notification,
    AuditLog,
    ActivityLog,
    UserSession,
    LoginAttempt,
    PasswordHistory,
    SystemSetting,
    APIKey,
    BackupHistory,
    FileAttachment,
    SystemAnnouncement,
    UserPreference,
    EmailTemplate,
    SMSProvider,
)


# ==========================================================
# Permission Serializer
# ==========================================================

class PermissionSerializer(serializers.ModelSerializer):

    class Meta:

        model = Permission

        fields = "__all__"

        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )


# ==========================================================
# Role Serializer
# ==========================================================

class RoleSerializer(serializers.ModelSerializer):

    permissions = serializers.SerializerMethodField()

    class Meta:

        model = Role

        fields = (
            "id",
            "name",
            "code",
            "description",
            "is_active",
            "permissions",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )

    def get_permissions(self, obj):

        permissions = Permission.objects.filter(
            permission_roles__role=obj
        ).distinct()

        return PermissionSerializer(
            permissions,
            many=True,
        ).data


# ==========================================================
# User Role Serializer
# ==========================================================

class UserRoleSerializer(serializers.ModelSerializer):

    role_name = serializers.CharField(
        source="role.name",
        read_only=True,
    )

    role_code = serializers.CharField(
        source="role.code",
        read_only=True,
    )

    class Meta:

        model = UserRole

        fields = (
            "id",
            "user",
            "role",
            "role_name",
            "role_code",
            "assigned_by",
            "assigned_at",
            "is_active",
        )

        read_only_fields = (
            "id",
            "assigned_at",
        )


# ==========================================================
# Role Permission Serializer
# ==========================================================

class RolePermissionSerializer(serializers.ModelSerializer):

    permission_name = serializers.CharField(
        source="permission.name",
        read_only=True,
    )

    permission_code = serializers.CharField(
        source="permission.code",
        read_only=True,
    )

    class Meta:

        model = RolePermission

        fields = (
            "id",
            "role",
            "permission",
            "permission_name",
            "permission_code",
        )

        read_only_fields = (
            "id",
        )

from django.contrib.auth.password_validation import validate_password


# ==========================================================
# User List Serializer
# ==========================================================

class UserListSerializer(serializers.ModelSerializer):

    full_name = serializers.SerializerMethodField()
    roles = serializers.SerializerMethodField()

    class Meta:

        model = User

        fields = (
            "id",
            "username",
            "employee_number",
            "first_name",
            "last_name",
            "full_name",
            "email",
            "phone_number",
            "profile_picture",
            "is_active",
            "is_locked",
            "roles",
            "last_login",
            "created_at",
        )

    def get_full_name(self, obj):

        return obj.get_full_name()

    def get_roles(self, obj):

        roles = Role.objects.filter(
            users__user=obj,
            users__is_active=True,
        )

        return RoleSerializer(
            roles,
            many=True,
        ).data


# ==========================================================
# User Detail Serializer
# ==========================================================

class UserDetailSerializer(serializers.ModelSerializer):

    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta:

        model = User

        exclude = (
            "password",
            "groups",
            "user_permissions",
        )

        read_only_fields = (
            "last_login",
            "created_at",
            "updated_at",
        )

    def get_roles(self, obj):

        roles = Role.objects.filter(
            users__user=obj,
            users__is_active=True,
        )

        return RoleSerializer(
            roles,
            many=True,
        ).data

    def get_permissions(self, obj):

        permissions = Permission.objects.filter(
            permission_roles__role__users__user=obj,
            permission_roles__role__users__is_active=True,
        ).distinct()

        return PermissionSerializer(
            permissions,
            many=True,
        ).data


# ==========================================================
# User Create Serializer
# ==========================================================

class UserCreateSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
    )

    confirm_password = serializers.CharField(
        write_only=True,
    )

    class Meta:

        model = User

        fields = (
            "username",
            "employee_number",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "password",
            "confirm_password",
        )

    def validate(self, attrs):

        if attrs["password"] != attrs["confirm_password"]:

            raise serializers.ValidationError(
                {
                    "confirm_password":
                    "Passwords do not match."
                }
            )

        return attrs

    def create(self, validated_data):

        validated_data.pop("confirm_password")

        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            **validated_data,
        )

        return user


# ==========================================================
# User Update Serializer
# ==========================================================

class UserUpdateSerializer(serializers.ModelSerializer):

    class Meta:

        model = User

        exclude = (
            "password",
            "groups",
            "user_permissions",
        )

        read_only_fields = (
            "username",
            "employee_number",
            "created_at",
            "updated_at",
        )


# ==========================================================
# Change Password Serializer
# ==========================================================

class ChangePasswordSerializer(serializers.Serializer):

    old_password = serializers.CharField(
        write_only=True,
    )

    new_password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
    )

    confirm_password = serializers.CharField(
        write_only=True,
    )

    def validate(self, attrs):

        if attrs["new_password"] != attrs["confirm_password"]:

            raise serializers.ValidationError(
                {
                    "confirm_password":
                    "Passwords do not match."
                }
            )

        return attrs


# ==========================================================
# Reset Password Serializer
# ==========================================================

class ResetPasswordSerializer(serializers.Serializer):

    password = serializers.CharField(
        write_only=True,
        validators=[validate_password],
    )

    confirm_password = serializers.CharField(
        write_only=True,
    )

    def validate(self, attrs):

        if attrs["password"] != attrs["confirm_password"]:

            raise serializers.ValidationError(
                {
                    "confirm_password":
                    "Passwords do not match."
                }
            )

        return attrs

# ==========================================================
# Notification Serializer
# ==========================================================

class NotificationSerializer(serializers.ModelSerializer):

    recipient_name = serializers.CharField(
        source="recipient.get_full_name",
        read_only=True,
    )

    class Meta:

        model = Notification

        fields = (
            "id",
            "recipient",
            "recipient_name",
            "title",
            "message",
            "priority",
            "is_read",
            "read_at",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
            "read_at",
        )


# ==========================================================
# Audit Log Serializer
# ==========================================================

class AuditLogSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    full_name = serializers.CharField(
        source="user.get_full_name",
        read_only=True,
    )

    class Meta:

        model = AuditLog

        fields = (
            "id",
            "user",
            "username",
            "full_name",
            "action",
            "module",
            "description",
            "object_id",
            "ip_address",
            "user_agent",
            "timestamp",
        )

        read_only_fields = (
            "id",
            "timestamp",
        )


# ==========================================================
# Activity Log Serializer
# ==========================================================

class ActivityLogSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    full_name = serializers.CharField(
        source="user.get_full_name",
        read_only=True,
    )

    class Meta:

        model = ActivityLog

        fields = (
            "id",
            "user",
            "username",
            "full_name",
            "module",
            "action",
            "description",
            "object_type",
            "object_id",
            "created_at",
        )

        read_only_fields = (
            "id",
            "created_at",
        )


# ==========================================================
# User Session Serializer
# ==========================================================

class UserSessionSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    full_name = serializers.CharField(
        source="user.get_full_name",
        read_only=True,
    )

    class Meta:

        model = UserSession

        fields = (
            "id",
            "user",
            "username",
            "full_name",
            "session_key",
            "ip_address",
            "browser",
            "operating_system",
            "device",
            "login_time",
            "last_activity",
            "logout_time",
            "is_active",
        )

        read_only_fields = (
            "id",
            "login_time",
            "last_activity",
            "logout_time",
        )


# ==========================================================
# Login Attempt Serializer
# ==========================================================

class LoginAttemptSerializer(serializers.ModelSerializer):

    class Meta:

        model = LoginAttempt

        fields = (
            "id",
            "username",
            "success",
            "failure_reason",
            "ip_address",
            "browser",
            "operating_system",
            "attempt_time",
        )

        read_only_fields = (
            "id",
            "attempt_time",
        )


# ==========================================================
# Password History Serializer
# ==========================================================

class PasswordHistorySerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    full_name = serializers.CharField(
        source="user.get_full_name",
        read_only=True,
    )

    class Meta:

        model = PasswordHistory

        fields = (
            "id",
            "user",
            "username",
            "full_name",
            "password",
            "created_at",
        )

        read_only_fields = (
            "id",
            "password",
            "created_at",
        )


# ==========================================================
# System Setting Serializer
# ==========================================================

class SystemSettingSerializer(serializers.ModelSerializer):

    class Meta:

        model = SystemSetting

        fields = "__all__"

        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )


# ==========================================================
# API Key Serializer
# ==========================================================

class APIKeySerializer(serializers.ModelSerializer):

    class Meta:

        model = APIKey

        fields = (
            "id",
            "name",
            "service",
            "api_key",
            "api_secret",
            "endpoint",
            "is_active",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )

        extra_kwargs = {
            "api_key": {
                "write_only": True,
            },
            "api_secret": {
                "write_only": True,
            },
        }


# ==========================================================
# Backup History Serializer
# ==========================================================

class BackupHistorySerializer(serializers.ModelSerializer):

    created_by_name = serializers.CharField(
        source="created_by.get_full_name",
        read_only=True,
    )

    class Meta:

        model = BackupHistory

        fields = (
            "id",
            "backup_type",
            "file_name",
            "file_path",
            "file_size",
            "status",
            "created_by",
            "created_by_name",
            "created_at",
        )

        read_only_fields = (
            "id",
            "created_at",
        )


# ==========================================================
# File Attachment Serializer
# ==========================================================

class FileAttachmentSerializer(serializers.ModelSerializer):

    uploaded_by_name = serializers.CharField(
        source="uploaded_by.get_full_name",
        read_only=True,
    )

    file_url = serializers.SerializerMethodField()

    class Meta:

        model = FileAttachment

        fields = (
            "id",
            "uploaded_by",
            "uploaded_by_name",
            "file",
            "file_url",
            "description",
            "uploaded_at",
        )

        read_only_fields = (
            "id",
            "uploaded_at",
            "file_url",
        )

    def get_file_url(self, obj):

        request = self.context.get("request")

        if obj.file:

            if request:

                return request.build_absolute_uri(
                    obj.file.url
                )

            return obj.file.url

        return None



# ==========================================================
# System Announcement Serializer
# ==========================================================

class SystemAnnouncementSerializer(serializers.ModelSerializer):

    created_by_name = serializers.CharField(
        source="created_by.get_full_name",
        read_only=True,
    )

    class Meta:

        model = SystemAnnouncement

        fields = (
            "id",
            "title",
            "message",
            "start_date",
            "end_date",
            "is_active",
            "created_by",
            "created_by_name",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )

    def validate(self, attrs):

        start_date = attrs.get(
            "start_date",
            getattr(self.instance, "start_date", None),
        )

        end_date = attrs.get(
            "end_date",
            getattr(self.instance, "end_date", None),
        )

        if start_date and end_date:

            if start_date >= end_date:

                raise serializers.ValidationError(
                    {
                        "end_date":
                        "End date must be greater than start date."
                    }
                )

        return attrs


# ==========================================================
# User Preference Serializer
# ==========================================================

class UserPreferenceSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    class Meta:

        model = UserPreference

        fields = (
            "id",
            "user",
            "username",
            "language",
            "theme",
            "timezone",
            "email_notifications",
            "sms_notifications",
            "push_notifications",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )


# ==========================================================
# Email Template Serializer
# ==========================================================

class EmailTemplateSerializer(serializers.ModelSerializer):

    class Meta:

        model = EmailTemplate

        fields = (
            "id",
            "name",
            "subject",
            "body",
            "description",
            "is_active",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )


# ==========================================================
# SMS Provider Serializer
# ==========================================================

class SMSProviderSerializer(serializers.ModelSerializer):

    class Meta:

        model = SMSProvider

        fields = (
            "id",
            "provider",
            "api_key",
            "api_secret",
            "sender_id",
            "endpoint",
            "is_default",
            "is_active",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "id",
            "created_at",
            "updated_at",
        )

        extra_kwargs = {
            "api_key": {
                "write_only": True,
            },
            "api_secret": {
                "write_only": True,
            },
        }


# ==========================================================
# User Profile Serializer
# ==========================================================

class UserProfileSerializer(serializers.ModelSerializer):

    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    preferences = UserPreferenceSerializer(read_only=True)

    class Meta:

        model = User

        fields = (
            "id",
            "username",
            "employee_number",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "profile_picture",
            "is_active",
            "is_locked",
            "last_login",
            "roles",
            "permissions",
            "preferences",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "created_at",
            "updated_at",
            "last_login",
        )

    def get_roles(self, obj):

        roles = Role.objects.filter(
            users__user=obj,
            users__is_active=True,
        )

        return RoleSerializer(
            roles,
            many=True,
        ).data

    def get_permissions(self, obj):

        permissions = Permission.objects.filter(
            permission_roles__role__users__user=obj,
            permission_roles__role__users__is_active=True,
        ).distinct()

        return PermissionSerializer(
            permissions,
            many=True,
        ).data


# ==========================================================
# Role Detail Serializer
# ==========================================================

class RoleDetailSerializer(serializers.ModelSerializer):

    permissions = PermissionSerializer(
        source="permission_set",
        many=True,
        read_only=True,
    )

    users = serializers.SerializerMethodField()

    class Meta:

        model = Role

        fields = (
            "id",
            "name",
            "code",
            "description",
            "is_active",
            "permissions",
            "users",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "created_at",
            "updated_at",
        )

    def get_users(self, obj):

        users = User.objects.filter(
            user_roles__role=obj,
            user_roles__is_active=True,
        )

        return UserListSerializer(
            users,
            many=True,
        ).data


# ==========================================================
# Permission Detail Serializer
# ==========================================================

class PermissionDetailSerializer(serializers.ModelSerializer):

    roles = serializers.SerializerMethodField()

    class Meta:

        model = Permission

        fields = (
            "id",
            "name",
            "code",
            "description",
            "roles",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "created_at",
            "updated_at",
        )

    def get_roles(self, obj):

        roles = Role.objects.filter(
            permission_roles__permission=obj
        ).distinct()

        return RoleSerializer(
            roles,
            many=True,
        ).data


# ==========================================================
# Dashboard Serializer
# ==========================================================

class DashboardSerializer(serializers.Serializer):

    total_users = serializers.IntegerField()
    active_users = serializers.IntegerField()
    locked_users = serializers.IntegerField()

    total_roles = serializers.IntegerField()
    total_permissions = serializers.IntegerField()

    unread_notifications = serializers.IntegerField()
    active_sessions = serializers.IntegerField()

    total_login_attempts = serializers.IntegerField()

    total_audit_logs = serializers.IntegerField()


# ==========================================================
# System Health Serializer
# ==========================================================

class SystemHealthSerializer(serializers.Serializer):

    database = serializers.CharField()

    system_setting = serializers.BooleanField()

    active_users = serializers.IntegerField()

    active_sessions = serializers.IntegerField()

    backup_available = serializers.BooleanField()

    announcement_count = serializers.IntegerField()

    server_time = serializers.DateTimeField()

    django_version = serializers.CharField()

    api_status = serializers.CharField()


# ==========================================================
# Dashboard Statistics Serializer
# ==========================================================

class DashboardStatisticsSerializer(serializers.Serializer):

    total_users = serializers.IntegerField()
    active_users = serializers.IntegerField()
    inactive_users = serializers.IntegerField()
    locked_users = serializers.IntegerField()

    total_roles = serializers.IntegerField()
    total_permissions = serializers.IntegerField()

    total_notifications = serializers.IntegerField()
    unread_notifications = serializers.IntegerField()

    total_sessions = serializers.IntegerField()
    active_sessions = serializers.IntegerField()

    total_login_attempts = serializers.IntegerField()

    total_audit_logs = serializers.IntegerField()

    total_announcements = serializers.IntegerField()

    total_api_keys = serializers.IntegerField()

    total_backups = serializers.IntegerField()

    generated_at = serializers.DateTimeField()


# ==========================================================
# Security Report Serializer
# ==========================================================

class SecurityReportSerializer(serializers.Serializer):

    total_users = serializers.IntegerField()

    active_users = serializers.IntegerField()

    locked_users = serializers.IntegerField()

    failed_login_attempts = serializers.IntegerField()

    active_sessions = serializers.IntegerField()

    api_keys = serializers.IntegerField()

    recent_audit_logs = serializers.IntegerField()

    recent_login_attempts = serializers.IntegerField()

    generated_at = serializers.DateTimeField()


# ==========================================================
# Activity Summary Serializer
# ==========================================================

class ActivitySummarySerializer(serializers.Serializer):

    user = UserListSerializer(read_only=True)

    total_activities = serializers.IntegerField()

    total_logins = serializers.IntegerField()

    total_notifications = serializers.IntegerField()

    total_sessions = serializers.IntegerField()

    latest_activity = serializers.DateTimeField()

    last_login = serializers.DateTimeField(
        allow_null=True
    )


# ==========================================================
# Bulk Role Assignment Serializer
# ==========================================================

class BulkRoleAssignmentSerializer(serializers.Serializer):

    users = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False,
    )

    role = serializers.IntegerField()

    is_active = serializers.BooleanField(
        default=True,
    )

    def validate_role(self, value):

        if not Role.objects.filter(
            pk=value
        ).exists():

            raise serializers.ValidationError(
                "Selected role does not exist."
            )

        return value

    def validate_users(self, value):

        users = User.objects.filter(
            id__in=value
        )

        if users.count() != len(value):

            raise serializers.ValidationError(
                "One or more users do not exist."
            )

        return value


# ==========================================================
# Bulk Permission Assignment Serializer
# ==========================================================

class BulkPermissionAssignmentSerializer(serializers.Serializer):

    role = serializers.IntegerField()

    permissions = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False,
    )

    def validate_role(self, value):

        if not Role.objects.filter(
            pk=value
        ).exists():

            raise serializers.ValidationError(
                "Selected role does not exist."
            )

        return value

    def validate_permissions(self, value):

        permissions = Permission.objects.filter(
            id__in=value
        )

        if permissions.count() != len(value):

            raise serializers.ValidationError(
                "One or more permissions do not exist."
            )

        return value


# ==========================================================
# Bulk Notification Serializer
# ==========================================================

class NotificationBulkSerializer(serializers.Serializer):

    recipients = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False,
    )

    title = serializers.CharField(
        max_length=255,
    )

    message = serializers.CharField()

    priority = serializers.ChoiceField(
        choices=Notification.PRIORITY_CHOICES,
        default="MEDIUM",
    )

    def validate_recipients(self, value):

        users = User.objects.filter(
            id__in=value,
            is_active=True,
        )

        if users.count() != len(value):

            raise serializers.ValidationError(
                "One or more selected users are invalid."
            )

        return value


# ==========================================================
# Login Serializer
# ==========================================================

class LoginSerializer(serializers.Serializer):

    username = serializers.CharField(
        max_length=150,
    )

    password = serializers.CharField(
        write_only=True,
        style={"input_type": "password"},
    )


# ==========================================================
# Logout Serializer
# ==========================================================

class LogoutSerializer(serializers.Serializer):

    refresh = serializers.CharField()


# ==========================================================
# Refresh Token Serializer
# ==========================================================

class RefreshTokenSerializer(serializers.Serializer):

    refresh = serializers.CharField()


# ==========================================================
# Change Email Serializer
# ==========================================================

class ChangeEmailSerializer(serializers.Serializer):

    current_email = serializers.EmailField()

    new_email = serializers.EmailField()

    confirm_email = serializers.EmailField()

    def validate(self, attrs):

        if attrs["new_email"] != attrs["confirm_email"]:

            raise serializers.ValidationError(
                {
                    "confirm_email":
                    "Email addresses do not match."
                }
            )

        if attrs["current_email"] == attrs["new_email"]:

            raise serializers.ValidationError(
                {
                    "new_email":
                    "New email must be different from the current email."
                }
            )

        return attrs


# ==========================================================
# User Search Serializer
# ==========================================================

class UserSearchSerializer(serializers.Serializer):

    keyword = serializers.CharField(
        required=False,
        allow_blank=True,
    )

    role = serializers.IntegerField(
        required=False,
    )

    is_active = serializers.BooleanField(
        required=False,
    )

    is_locked = serializers.BooleanField(
        required=False,
    )


# ==========================================================
# Global Search Serializer
# ==========================================================

class GlobalSearchSerializer(serializers.Serializer):

    query = serializers.CharField(
        max_length=255,
    )


# ==========================================================
# Generic Response Serializer
# ==========================================================

class MessageSerializer(serializers.Serializer):

    success = serializers.BooleanField()

    message = serializers.CharField()

    data = serializers.JSONField(
        required=False,
    )


# ==========================================================
# Bulk ID Serializer
# ==========================================================

class BulkIDSerializer(serializers.Serializer):

    ids = serializers.ListField(
        child=serializers.IntegerField(),
        allow_empty=False,
    )


# ==========================================================
# Serializer Exports
# ==========================================================

__all__ = [

    # User
    "UserListSerializer",
    "UserDetailSerializer",
    "UserCreateSerializer",
    "UserUpdateSerializer",
    "UserProfileSerializer",

    # Authentication
    "LoginSerializer",
    "LogoutSerializer",
    "RefreshTokenSerializer",
    "ChangePasswordSerializer",
    "ResetPasswordSerializer",
    "ChangeEmailSerializer",

    # Role & Permission
    "RoleSerializer",
    "RoleDetailSerializer",
    "PermissionSerializer",
    "PermissionDetailSerializer",
    "UserRoleSerializer",
    "RolePermissionSerializer",

    # Notifications
    "NotificationSerializer",
    "NotificationBulkSerializer",

    # Logs
    "AuditLogSerializer",
    "ActivityLogSerializer",
    "LoginAttemptSerializer",
    "UserSessionSerializer",
    "PasswordHistorySerializer",

    # Configuration
    "SystemSettingSerializer",
    "SystemAnnouncementSerializer",
    "UserPreferenceSerializer",
    "EmailTemplateSerializer",
    "SMSProviderSerializer",
    "APIKeySerializer",
    "BackupHistorySerializer",
    "FileAttachmentSerializer",

    # Reports
    "DashboardSerializer",
    "DashboardStatisticsSerializer",
    "SecurityReportSerializer",
    "ActivitySummarySerializer",

    # Bulk Operations
    "BulkRoleAssignmentSerializer",
    "BulkPermissionAssignmentSerializer",
    "BulkIDSerializer",

    # Utilities
    "GlobalSearchSerializer",
    "UserSearchSerializer",
    "MessageSerializer",
]