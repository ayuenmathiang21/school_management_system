# ==========================================================
# CORE VIEWS
# School Management System
# Django REST Framework
# ==========================================================

import csv
import io
import os
import platform
import subprocess
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate
from django.contrib.auth.hashers import check_password
from django.core.cache import cache
from django.core.files.base import ContentFile
from django.db import connection, transaction
from django.db.models import Count, Q, Sum
from django.http import HttpResponse
from django.utils import timezone
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.core.exceptions import ValidationError

from rest_framework import serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from rest_framework_simplejwt.tokens import RefreshToken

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
    UserPreference as UserPreferenceModel,
)


# School Management Models
from students.models import Student
from teachers.models import Teacher
from academics.models import SchoolClass
from examination.models import Exam
from fees.models import Payment


# ==========================================================
# SERIALIZERS
# ==========================================================



class UserSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        required=False,
        min_length=8,
    )

    class Meta:
        model = User
        fields = "__all__"

        read_only_fields = (
            "id",
            "date_joined",
            "last_login",
            "last_password_change",
            "created_at",
            "updated_at",
        )

    def create(self, validated_data):
        password = validated_data.pop("password", None)

        user = User(**validated_data)

        if password:
            user.set_password(password)

        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop("password", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)

        if password:
            instance.set_password(password)
            instance.last_password_change = timezone.now()
            instance.must_change_password = False

        instance.save()
        return instance


class RoleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Role
        fields = "__all__"


class PermissionSerializer(serializers.ModelSerializer):

    class Meta:
        model = Permission
        fields = "__all__"


class RolePermissionSerializer(serializers.ModelSerializer):

    class Meta:
        model = RolePermission
        fields = "__all__"


class UserRoleSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserRole
        fields = "__all__"

    def create(self, validated_data):
        request = self.context.get("request")

        if request and request.user.is_authenticated:
            validated_data["assigned_by"] = request.user

        return super().create(validated_data)


class NotificationSerializer(serializers.ModelSerializer):

    class Meta:
        model = Notification
        fields = "__all__"


class AuditLogSerializer(serializers.ModelSerializer):

    username = serializers.CharField(
        source="user.username",
        read_only=True,
    )

    class Meta:
        model = AuditLog
        fields = "__all__"


class LoginAttemptSerializer(serializers.ModelSerializer):

    class Meta:
        model = LoginAttempt
        fields = "__all__"


class UserSessionSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserSession
        fields = "__all__"


class SystemSettingSerializer(serializers.ModelSerializer):

    class Meta:
        model = SystemSetting
        fields = "__all__"


class UserPreferenceSerializer(serializers.ModelSerializer):

    class Meta:
        model = UserPreferenceModel
        fields = "__all__"


class SystemAnnouncementSerializer(serializers.ModelSerializer):

    class Meta:
        model = SystemAnnouncement
        fields = "__all__"


class EmailTemplateSerializer(serializers.ModelSerializer):

    class Meta:
        model = EmailTemplate
        fields = "__all__"


class SMSProviderSerializer(serializers.ModelSerializer):

    class Meta:
        model = SMSProvider
        fields = "__all__"


class FileAttachmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = FileAttachment
        fields = "__all__"


class APIKeySerializer(serializers.ModelSerializer):

    class Meta:
        model = APIKey
        fields = "__all__"

        extra_kwargs = {
            "api_key": {"write_only": True},
            "api_secret": {"write_only": True},
        }


class BackupHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model = BackupHistory
        fields = "__all__"


# ==========================================================
# HELPER FUNCTIONS
# ==========================================================

def get_client_ip(request):

    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")

    if forwarded:
        return forwarded.split(",")[0].strip()

    return request.META.get("REMOTE_ADDR")


def get_user_agent(request):

    return request.META.get(
        "HTTP_USER_AGENT",
        "",
    )


def create_audit_log(
    user,
    action,
    module,
    description,
    request=None,
    object_id="",
):

    ip_address = None
    user_agent = ""

    if request:

        ip_address = get_client_ip(request)

        user_agent = get_user_agent(request)

    return AuditLog.objects.create(
        user=user if getattr(user, "is_authenticated", False) else None,
        action=action,
        module=module,
        object_id=str(object_id),
        description=description,
        ip_address=ip_address,
        user_agent=user_agent,
    )


def create_activity_log(
    user,
    module,
    action,
    description,
    object_type="",
    object_id="",
):

    return ActivityLog.objects.create(
        user=user if getattr(user, "is_authenticated", False) else None,
        module=module,
        action=action,
        description=description,
        object_type=object_type,
        object_id=str(object_id),
    )


def get_active_system_setting():

    return SystemSetting.objects.filter(
        is_active=True
    ).first()


# ==========================================================
# AUTHENTICATION
# ==========================================================

class LoginView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        username = request.data.get("username")
        password = request.data.get("password")

        if not username or not password:

            return Response(
                {
                    "detail": "Username and password are required."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.filter(
            username=username
        ).first()

        ip_address = get_client_ip(request)

        if user and user.is_locked:

            LoginAttempt.objects.create(
                username=username,
                ip_address=ip_address,
                browser=get_user_agent(request),
                operating_system=platform.system(),
                success=False,
                failure_reason="Account is locked.",
            )

            return Response(
                {
                    "detail": "Account is locked."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        authenticated_user = authenticate(
            request=request,
            username=username,
            password=password,
        )

        if authenticated_user is None:

            if user:

                user.increment_failed_login()

            LoginAttempt.objects.create(
                username=username,
                ip_address=ip_address,
                browser=get_user_agent(request),
                operating_system=platform.system(),
                success=False,
                failure_reason="Invalid username or password.",
            )

            return Response(
                {
                    "detail": "Invalid username or password."
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not authenticated_user.is_active:

            return Response(
                {
                    "detail": "This account is inactive."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        authenticated_user.reset_failed_login()

        refresh = RefreshToken.for_user(
            authenticated_user
        )

        LoginAttempt.objects.create(
            username=username,
            ip_address=ip_address,
            browser=get_user_agent(request),
            operating_system=platform.system(),
            success=True,
            failure_reason="",
        )

        user_session = UserSession.objects.create(
            user=authenticated_user,
            session_key=str(refresh),
            ip_address=ip_address,
            browser=get_user_agent(request),
            operating_system=platform.system(),
            device=request.META.get(
                "HTTP_SEC_CH_UA_PLATFORM",
                "",
            ),
        )

        create_audit_log(
            authenticated_user,
            "LOGIN",
            "CORE",
            "User logged into the system.",
            request,
        )

        create_activity_log(
            authenticated_user,
            "Authentication",
            "LOGIN",
            "Successful user login.",
        )

        return Response(
            {
                "message": "Login successful.",
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(
                    authenticated_user
                ).data,
                "session_id": user_session.id,
            },
            status=status.HTTP_200_OK,
        )


class LogoutView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        refresh_token = request.data.get("refresh")

        if refresh_token:

            try:

                token = RefreshToken(refresh_token)
                token.blacklist()

            except Exception:
                pass

        UserSession.objects.filter(
            user=request.user,
            is_active=True,
        ).update(
            logout_time=timezone.now(),
            last_activity=timezone.now(),
            is_active=False,
        )

        create_audit_log(
            request.user,
            "LOGOUT",
            "CORE",
            "User logged out.",
            request,
        )

        create_activity_log(
            request.user,
            "Authentication",
            "LOGOUT",
            "User logged out.",
        )

        return Response(
            {
                "message": "Logout successful."
            }
        )

# ==========================================================
# PASSWORD RESET
# ==========================================================

class PasswordResetRequestAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        email = request.data.get("email", "").strip().lower()

        if not email:
            return Response(
                {"email": ["Email address is required."]},
                status=status.HTTP_400_BAD_REQUEST,
            )

        user = User.objects.filter(
            email__iexact=email,
            is_active=True,
        ).first()

        # Do not reveal whether an email belongs to an account.
        if user:
            uid = urlsafe_base64_encode(force_bytes(user.pk))
            token = default_token_generator.make_token(user)

            frontend_url = settings.FRONTEND_URL.rstrip("/")

            reset_link = (
                f"{frontend_url}/reset-password"
                f"?uid={uid}&token={token}"
            )

            send_mail(
                subject="Password Reset - School Management System",
                message=(
                    f"Hello {user.first_name or user.username},\n\n"
                    "A password reset was requested for your account.\n\n"
                    f"Reset your password using this link:\n{reset_link}\n\n"
                    "If you did not request this, ignore this email."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[user.email],
                fail_silently=False,
            )

        return Response(
            {
                "message": (
                    "If an active account exists for that email, "
                    "a password-reset link will be sent."
                )
            },
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        uid = request.data.get("uid")
        token = request.data.get("token")
        new_password = request.data.get("new_password")
        confirm_password = request.data.get("confirm_password")

        if not all([uid, token, new_password, confirm_password]):
            return Response(
                {"detail": "All fields are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if new_password != confirm_password:
            return Response(
                {
                    "confirm_password": [
                        "Password confirmation does not match."
                    ]
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            user_id = force_str(urlsafe_base64_decode(uid))

            user = User.objects.get(
                pk=user_id,
                is_active=True,
            )

        except (
            TypeError,
            ValueError,
            OverflowError,
            User.DoesNotExist,
        ):
            return Response(
                {"detail": "Invalid or expired reset link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not default_token_generator.check_token(user, token):
            return Response(
                {"detail": "Invalid or expired reset link."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Apply Django password validators.
        try:
            validate_password(new_password, user=user)

        except ValidationError as exc:
            return Response(
                {"new_password": list(exc.messages)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Prevent reuse of previously recorded passwords.
        previous_passwords = PasswordHistory.objects.filter(
            user=user
        ).values_list("password", flat=True)

        for old_password in previous_passwords:
            if check_password(new_password, old_password):
                return Response(
                    {
                        "new_password": [
                            "You cannot reuse a previous password."
                        ]
                    },
                    status=status.HTTP_400_BAD_REQUEST,
                )

        # Change password.
        # Your pre_save signal should record the old password hash.
        user.set_password(new_password)
        user.last_password_change = timezone.now()
        user.must_change_password = False

        user.save(
            update_fields=[
                "password",
                "last_password_change",
                "must_change_password",
            ]
        )

        create_audit_log(
            user,
            "UPDATE",
            "SECURITY",
            "Password reset completed successfully.",
        )

        return Response(
            {
                "message": "Password reset successfully."
            },
            status=status.HTTP_200_OK,
        )



# ==========================================================
# DASHBOARD
# ==========================================================

class DashboardAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        return Response(
            {
                "message": "School Management System Dashboard",

                "user": UserSerializer(
                    request.user
                ).data,

                "summary": {
                    # Existing system statistics
                    "users": User.objects.count(),
                    "active_users": User.objects.filter(
                        is_active=True
                    ).count(),
                    "roles": Role.objects.count(),
                    "permissions": Permission.objects.count(),
                    "notifications": Notification.objects.filter(
                        recipient=request.user,
                        is_read=False,
                    ).count(),

                    # School statistics
                    "students": Student.objects.count(),
                    "teachers": Teacher.objects.count(),
                    "classes": SchoolClass.objects.count(),
                    "examinations": Exam.objects.count(),


                    # Fee collection
                    "fee_collection": Payment.objects.filter(
                         status="COMPLETED"
                    ).aggregate(
                        total=Sum("amount")
                        )["total"] or 0,

                    
                },
            }
        )


class DashboardOverviewAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        from attendance.models import AttendanceRecord
        from fees.models import Invoice

        return Response({

            # Student statistics
            "students": Student.objects.count(),

            "active_students": Student.objects.filter(
                current_status="Active"
            ).count(),

            # Staff and academic statistics
            "teachers": Teacher.objects.count(),

            "classes": SchoolClass.objects.count(),

            "attendance_records": AttendanceRecord.objects.count(),

            "exams": Exam.objects.count(),

            # Fee statistics
            "invoices": Invoice.objects.exclude(
                status="CANCELLED"
            ).count(),

            "payments": Payment.objects.filter(
                status="COMPLETED"
            ).count(),

            "outstanding_balance": Invoice.objects.exclude(
                status="CANCELLED"
            ).aggregate(
                total=Sum("balance")
            )["total"] or 0,

            # Notifications
            "unread_notifications": Notification.objects.filter(
                recipient=request.user,
                is_read=False
            ).count(),

        })



class DashboardSummaryAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        return Response(
            {
                "total_users": User.objects.count(),
                "active_users": User.objects.filter(
                    is_active=True
                ).count(),
                "inactive_users": User.objects.filter(
                    is_active=False
                ).count(),
                "locked_users": User.objects.filter(
                    is_locked=True
                ).count(),
                "roles": Role.objects.count(),
                "permissions": Permission.objects.count(),
                "active_sessions": UserSession.objects.filter(
                    is_active=True
                ).count(),
                "unread_notifications": Notification.objects.filter(
                    recipient=request.user,
                    is_read=False,
                ).count(),
                "audit_logs": AuditLog.objects.count(),
            }
        )


class RecentActivityAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        activities = ActivityLog.objects.select_related(
            "user"
        ).order_by(
            "-created_at"
        )[:20]

        data = []

        for activity in activities:

            data.append(
                {
                    "id": activity.id,
                    "user": (
                        activity.user.username
                        if activity.user
                        else "System"
                    ),
                    "module": activity.module,
                    "action": activity.action,
                    "description": activity.description,
                    "created_at": activity.created_at,
                }
            )

        return Response(data)


class SystemHealthAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        database_status = "healthy"

        try:

            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")

        except Exception:

            database_status = "error"

        return Response(
            {
                "status": (
                    "healthy"
                    if database_status == "healthy"
                    else "degraded"
                ),
                "database": database_status,
                "cache": "available",
                "debug": settings.DEBUG,
                "python_version": platform.python_version(),
                "django_version": getattr(
                    __import__("django"),
                    "get_version",
                )(),
                "server_time": timezone.now(),
            }
        )


# ==========================================================
# SYSTEM ADMINISTRATION
# ==========================================================

class SystemAdministrationAPIView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        return Response(
            {
                "system": "School Management System",
                "database_engine": connection.vendor,
                "database_name": connection.settings_dict.get(
                    "NAME"
                ),
                "total_users": User.objects.count(),
                "total_roles": Role.objects.count(),
                "total_permissions": Permission.objects.count(),
                "server_time": timezone.now(),
            }
        )


class MaintenanceModeAPIView(APIView):

    permission_classes = [IsAdminUser]

    CACHE_KEY = "school_system_maintenance_mode"

    def get(self, request):

        enabled = cache.get(
            self.CACHE_KEY,
            False,
        )

        return Response(
            {
                "maintenance_mode": enabled
            }
        )

    def post(self, request):

        enabled = request.data.get(
            "maintenance_mode"
        )

        if isinstance(enabled, str):

            enabled = enabled.lower() in [
                "true",
                "1",
                "yes",
                "on",
            ]

        cache.set(
            self.CACHE_KEY,
            bool(enabled),
            timeout=None,
        )

        create_audit_log(
            request.user,
            "UPDATE",
            "SYSTEM",
            f"Maintenance mode changed to {bool(enabled)}.",
            request,
        )

        return Response(
            {
                "maintenance_mode": bool(enabled),
                "message": "Maintenance mode updated.",
            }
        )


class DatabaseBackupAPIView(APIView):

    permission_classes = [IsAdminUser]

    def post(self, request):

        backup_type = request.data.get(
            "backup_type",
            "DATABASE",
        )

        timestamp = timezone.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        backup_dir = os.path.join(
            settings.BASE_DIR,
            "backups",
        )

        os.makedirs(
            backup_dir,
            exist_ok=True,
        )

        database_name = connection.settings_dict.get(
            "NAME"
        )

        filename = (
            f"{database_name}_{timestamp}.sql"
        )

        file_path = os.path.join(
            backup_dir,
            filename,
        )

        engine = connection.vendor

        try:

            if engine == "mysql":

                config = connection.settings_dict

                command = [
                    "mysqldump",
                    "-h",
                    config.get("HOST") or "localhost",
                    "-P",
                    str(
                        config.get("PORT")
                        or 3306
                    ),
                    "-u",
                    config.get("USER") or "",
                    database_name,
                ]

                password = config.get(
                    "PASSWORD"
                )

                env = os.environ.copy()

                if password:
                    env["MYSQL_PWD"] = str(
                        password
                    )

                with open(
                    file_path,
                    "wb",
                ) as backup_file:

                    subprocess.run(
                        command,
                        stdout=backup_file,
                        stderr=subprocess.PIPE,
                        env=env,
                        check=True,
                    )

            else:

                return Response(
                    {
                        "detail": (
                            "Automatic database backup "
                            "is currently implemented "
                            "for MySQL."
                        )
                    },
                    status=status.HTTP_501_NOT_IMPLEMENTED,
                )

            file_size = os.path.getsize(
                file_path
            )

            history = BackupHistory.objects.create(
                backup_type=backup_type,
                file_name=filename,
                file_path=file_path,
                file_size=file_size,
                status="SUCCESS",
                created_by=request.user,
            )

            create_audit_log(
                request.user,
                "CREATE",
                "BACKUP",
                "Database backup created.",
                request,
                history.id,
            )

            return Response(
                {
                    "message": "Database backup created successfully.",
                    "backup": BackupHistorySerializer(
                        history
                    ).data,
                },
                status=status.HTTP_201_CREATED,
            )

        except Exception as exc:

            BackupHistory.objects.create(
                backup_type=backup_type,
                file_name=filename,
                file_path=file_path,
                file_size=0,
                status="FAILED",
                created_by=request.user,
            )

            return Response(
                {
                    "detail": "Database backup failed.",
                    "error": str(exc),
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class DatabaseRestoreAPIView(APIView):

    permission_classes = [IsAdminUser]

    def post(self, request):

        return Response(
            {
                "detail": (
                    "Database restore is disabled through "
                    "the API for safety. Restore the SQL "
                    "backup using the database administration "
                    "tools after verifying the backup."
                )
            },
            status=status.HTTP_501_NOT_IMPLEMENTED,
        )


# ==========================================================
# SYSTEM CONFIGURATION
# ==========================================================

class SchoolInformationAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        setting = get_active_system_setting()

        if not setting:

            return Response(
                {
                    "detail": "School information has not been configured."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            SystemSettingSerializer(setting).data
        )

    def put(self, request):

        if not request.user.is_staff:

            return Response(
                {
                    "detail": "Administrator permission required."
                },
                status=status.HTTP_403_FORBIDDEN,
            )

        setting = get_active_system_setting()

        if not setting:
            setting = SystemSetting()

        serializer = SystemSettingSerializer(
            setting,
            data=request.data,
            partial=True,
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save(
            is_active=True
        )

        create_audit_log(
            request.user,
            "UPDATE",
            "SETTINGS",
            "School information updated.",
            request,
        )

        return Response(
            serializer.data
        )


class EmailConfigurationAPIView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        email_settings = {
            "EMAIL_BACKEND": getattr(
                settings,
                "EMAIL_BACKEND",
                "",
            ),
            "EMAIL_HOST": getattr(
                settings,
                "EMAIL_HOST",
                "",
            ),
            "EMAIL_PORT": getattr(
                settings,
                "EMAIL_PORT",
                "",
            ),
            "EMAIL_USE_TLS": getattr(
                settings,
                "EMAIL_USE_TLS",
                False,
            ),
            "EMAIL_USE_SSL": getattr(
                settings,
                "EMAIL_USE_SSL",
                False,
            ),
            "EMAIL_HOST_USER": getattr(
                settings,
                "EMAIL_HOST_USER",
                "",
            ),
            "configured": bool(
                getattr(
                    settings,
                    "EMAIL_HOST",
                    None,
                )
            ),
        }

        return Response(
            email_settings
        )


class SMSConfigurationAPIView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        providers = SMSProvider.objects.all()

        return Response(
            SMSProviderSerializer(
                providers,
                many=True,
            ).data
        )

    def post(self, request):

        serializer = SMSProviderSerializer(
            data=request.data
        )

        serializer.is_valid(
            raise_exception=True
        )

        provider = serializer.save()

        create_audit_log(
            request.user,
            "CREATE",
            "SETTINGS",
            "SMS provider configuration created.",
            request,
            provider.id,
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )


class SecurityConfigurationAPIView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        return Response(
            {
                "password_minimum_length": 8,
                "account_lockout_threshold": 5,
                "jwt_enabled": True,
                "authentication": "JWT",
                "csrf_protection": True,
                "https_recommended": True,
                "audit_logging": True,
            }
        )


class BackupConfigurationAPIView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        backups = BackupHistory.objects.all()[:20]

        return Response(
            {
                "backup_count": BackupHistory.objects.count(),
                "successful_backups": BackupHistory.objects.filter(
                    status="SUCCESS"
                ).count(),
                "failed_backups": BackupHistory.objects.filter(
                    status="FAILED"
                ).count(),
                "recent_backups": BackupHistorySerializer(
                    backups,
                    many=True,
                ).data,
            }
        )


# ==========================================================
# REPORTS
# ==========================================================

class SystemAnalyticsAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        return Response(
            {
                "users": User.objects.count(),
                "active_users": User.objects.filter(
                    is_active=True
                ).count(),
                "locked_users": User.objects.filter(
                    is_locked=True
                ).count(),
                "roles": Role.objects.count(),
                "permissions": Permission.objects.count(),
                "notifications": Notification.objects.count(),
                "audit_logs": AuditLog.objects.count(),
                "login_attempts": LoginAttempt.objects.count(),
                "sessions": UserSession.objects.count(),
                "files": FileAttachment.objects.count(),
                "backups": BackupHistory.objects.count(),
            }
        )


class UserActivityReportAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        activities = ActivityLog.objects.select_related(
            "user"
        ).order_by(
            "-created_at"
        )

        data = []

        for item in activities[:100]:

            data.append(
                {
                    "id": item.id,
                    "username": (
                        item.user.username
                        if item.user
                        else "System"
                    ),
                    "module": item.module,
                    "action": item.action,
                    "description": item.description,
                    "object_type": item.object_type,
                    "object_id": item.object_id,
                    "created_at": item.created_at,
                }
            )

        return Response(data)


class LoginReportAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        total = LoginAttempt.objects.count()

        successful = LoginAttempt.objects.filter(
            success=True
        ).count()

        failed = LoginAttempt.objects.filter(
            success=False
        ).count()

        return Response(
            {
                "total_attempts": total,
                "successful": successful,
                "failed": failed,
                "success_rate": (
                    round(
                        successful / total * 100,
                        2,
                    )
                    if total
                    else 0
                ),
            }
        )


class SessionReportAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        return Response(
            {
                "total_sessions": UserSession.objects.count(),
                "active_sessions": UserSession.objects.filter(
                    is_active=True
                ).count(),
                "ended_sessions": UserSession.objects.filter(
                    is_active=False
                ).count(),
            }
        )


class NotificationReportAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        notifications = Notification.objects.filter(
            recipient=request.user
        )

        return Response(
            {
                "total": notifications.count(),
                "read": notifications.filter(
                    is_read=True
                ).count(),
                "unread": notifications.filter(
                    is_read=False
                ).count(),
                "urgent": notifications.filter(
                    priority="URGENT"
                ).count(),
                "high": notifications.filter(
                    priority="HIGH"
                ).count(),
            }
        )


class RoleDistributionAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        roles = Role.objects.annotate(
            user_count=Count(
                "users",
                filter=Q(
                    users__is_active=True
                ),
            )
        )

        data = []

        for role in roles:

            data.append(
                {
                    "id": role.id,
                    "name": role.name,
                    "code": role.code,
                    "user_count": role.user_count,
                }
            )

        return Response(data)


# ==========================================================
# CHARTS
# ==========================================================

class DailyLoginChartAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        today = timezone.localdate()

        data = []

        for days_ago in range(6, -1, -1):

            day = today - timedelta(
                days=days_ago
            )

            count = LoginAttempt.objects.filter(
                success=True,
                attempt_time__date=day,
            ).count()

            data.append(
                {
                    "date": day,
                    "count": count,
                }
            )

        return Response(data)


class NotificationChartAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        queryset = Notification.objects.filter(
            recipient=request.user
        )

        return Response(
            {
                "read": queryset.filter(
                    is_read=True
                ).count(),
                "unread": queryset.filter(
                    is_read=False
                ).count(),
                "low": queryset.filter(
                    priority="LOW"
                ).count(),
                "medium": queryset.filter(
                    priority="MEDIUM"
                ).count(),
                "high": queryset.filter(
                    priority="HIGH"
                ).count(),
                "urgent": queryset.filter(
                    priority="URGENT"
                ).count(),
            }
        )


class AuditActionChartAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        result = (
            AuditLog.objects
            .values("action")
            .annotate(total=Count("id"))
            .order_by("-total")
        )

        return Response(
            list(result)
        )


# ==========================================================
# USER PROFILE
# ==========================================================

class UserProfileAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get(self, request):

        return Response(
            UserSerializer(
                request.user
            ).data
        )

    def put(self, request):

        serializer = UserSerializer(
            request.user,
            data=request.data,
            partial=True,
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        create_audit_log(
            request.user,
            "UPDATE",
            "PROFILE",
            "User profile updated.",
            request,
            request.user.id,
        )

        return Response(
            serializer.data
        )


class ChangePasswordAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        current_password = request.data.get(
            "current_password"
        )

        new_password = request.data.get(
            "new_password"
        )

        if not current_password or not new_password:

            return Response(
                {
                    "detail": (
                        "Current password and "
                        "new password are required."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not check_password(
            current_password,
            request.user.password,
        ):

            return Response(
                {
                    "detail": "Current password is incorrect."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        if len(new_password) < 8:

            return Response(
                {
                    "detail": (
                        "New password must contain "
                        "at least 8 characters."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        request.user.set_password(
            new_password
        )

        request.user.last_password_change = (
            timezone.now()
        )

        request.user.must_change_password = False

        request.user.save(
            update_fields=[
                "password",
                "last_password_change",
                "must_change_password",
            ]
        )

        PasswordHistory.objects.create(
            user=request.user,
            password=request.user.password,
        )

        create_audit_log(
            request.user,
            "UPDATE",
            "SECURITY",
            "User password changed.",
            request,
        )

        return Response(
            {
                "message": "Password changed successfully."
            }
        )


class UserPreferenceAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def get_object(self):

        preference, created = (
            UserPreferenceModel.objects.get_or_create(
                user=self.request.user
            )
        )

        return preference

    def get(self, request):

        preference = self.get_object()

        return Response(
            UserPreferenceSerializer(
                preference
            ).data
        )

    def put(self, request):

        preference = self.get_object()

        serializer = UserPreferenceSerializer(
            preference,
            data=request.data,
            partial=True,
        )

        serializer.is_valid(
            raise_exception=True
        )

        serializer.save()

        return Response(
            serializer.data
        )


# ==========================================================
# EXPORT APIs
# ==========================================================

class ExportUsersAPIView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        response = HttpResponse(
            content_type="text/csv"
        )

        response[
            "Content-Disposition"
        ] = 'attachment; filename="users.csv"'

        writer = csv.writer(response)

        writer.writerow(
            [
                "ID",
                "Username",
                "First Name",
                "Last Name",
                "Email",
                "Phone",
                "Gender",
                "Employee Number",
                "Is Active",
                "Date Joined",
            ]
        )

        for user in User.objects.all():

            writer.writerow(
                [
                    user.id,
                    user.username,
                    user.first_name,
                    user.last_name,
                    user.email,
                    user.phone,
                    user.gender,
                    user.employee_number,
                    user.is_active,
                    user.date_joined,
                ]
            )

        create_audit_log(
            request.user,
            "EXPORT",
            "USERS",
            "Users exported to CSV.",
            request,
        )

        return response


class ExportAuditLogsAPIView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        response = HttpResponse(
            content_type="text/csv"
        )

        response[
            "Content-Disposition"
        ] = 'attachment; filename="audit_logs.csv"'

        writer = csv.writer(response)

        writer.writerow(
            [
                "ID",
                "User",
                "Action",
                "Module",
                "Object ID",
                "Description",
                "IP Address",
                "Timestamp",
            ]
        )

        logs = AuditLog.objects.select_related(
            "user"
        ).all()

        for log in logs:

            writer.writerow(
                [
                    log.id,
                    (
                        log.user.username
                        if log.user
                        else "System"
                    ),
                    log.action,
                    log.module,
                    log.object_id,
                    log.description,
                    log.ip_address,
                    log.timestamp,
                ]
            )

        create_audit_log(
            request.user,
            "EXPORT",
            "AUDIT",
            "Audit logs exported to CSV.",
            request,
        )

        return response


# ==========================================================
# SYSTEM UTILITIES
# ==========================================================

class SystemDiagnosticsAPIView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request):

        checks = {}

        try:

            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")

            checks["database"] = "OK"

        except Exception as exc:

            checks["database"] = f"ERROR: {exc}"

        try:

            cache.set(
                "diagnostic_test",
                "OK",
                30,
            )

            checks["cache"] = (
                "OK"
                if cache.get(
                    "diagnostic_test"
                )
                == "OK"
                else "ERROR"
            )

        except Exception as exc:

            checks["cache"] = f"ERROR: {exc}"

        checks["python"] = platform.python_version()

        checks["operating_system"] = (
            platform.system()
        )

        checks["django"] = getattr(
            __import__("django"),
            "get_version",
        )()

        checks["database_engine"] = (
            connection.vendor
        )

        return Response(checks)


class SystemResetAPIView(APIView):

    permission_classes = [IsAdminUser]

    def post(self, request):

        confirmation = request.data.get(
            "confirmation"
        )

        if confirmation != "RESET_SYSTEM":

            return Response(
                {
                    "detail": (
                        "System reset requires "
                        "confirmation='RESET_SYSTEM'."
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                "detail": (
                    "System reset is intentionally "
                    "disabled from the API. "
                    "Use Django management commands "
                    "or database administration tools "
                    "for destructive operations."
                )
            },
            status=status.HTTP_501_NOT_IMPLEMENTED,
        )


# ==========================================================
# USER VIEWSET
# ==========================================================

class UserViewSet(viewsets.ModelViewSet):

    queryset = User.objects.all().order_by(
        "username"
    )
    parser_classes = [MultiPartParser, FormParser, JSONParser]

    serializer_class = UserSerializer

    permission_classes = [IsAuthenticated]

    def get_permissions(self):

        if self.action in [
            "create",
            "destroy",
        ]:

            return [IsAdminUser()]

        return [IsAuthenticated()]

    def perform_create(self, serializer):

        user = serializer.save()

        create_audit_log(
            self.request.user,
            "CREATE",
            "USERS",
            f"Created user {user.username}.",
            self.request,
            user.id,
        )

    def perform_update(self, serializer):

        user = serializer.save()

        create_audit_log(
            self.request.user,
            "UPDATE",
            "USERS",
            f"Updated user {user.username}.",
            self.request,
            user.id,
        )

    def perform_destroy(self, instance):

        username = instance.username
        user_id = instance.id

        create_audit_log(
            self.request.user,
            "DELETE",
            "USERS",
            f"Deleted user {username}.",
            self.request,
            user_id,
        )

        instance.delete()

    @action(
        detail=True,
        methods=["post"],
    )
    def lock(self, request, pk=None):

        user = self.get_object()

        user.is_locked = True

        user.save(
            update_fields=["is_locked"]
        )

        return Response(
            {
                "message": "User account locked."
            }
        )

    @action(
        detail=True,
        methods=["post"],
    )
    def unlock(self, request, pk=None):

        user = self.get_object()

        user.is_locked = False
        user.failed_login_attempts = 0

        user.save(
            update_fields=[
                "is_locked",
                "failed_login_attempts",
            ]
        )

        return Response(
            {
                "message": "User account unlocked."
            }
        )

    @action(
        detail=True,
        methods=["post"],
    )
    def reset_password(self, request, pk=None):

        user = self.get_object()

        temporary_password = request.data.get(
            "password"
        )

        if not temporary_password:

            return Response(
                {
                    "detail": "Password is required."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        user.set_password(
            temporary_password
        )

        user.must_change_password = True

        user.last_password_change = (
            timezone.now()
        )

        user.save(
            update_fields=[
                "password",
                "must_change_password",
                "last_password_change",
            ]
        )

        PasswordHistory.objects.create(
            user=user,
            password=user.password,
        )

        return Response(
            {
                "message": "Password reset successfully."
            }
        )


# ==========================================================
# ROLE VIEWSET
# ==========================================================

class RoleViewSet(viewsets.ModelViewSet):

    queryset = Role.objects.all().order_by(
        "name"
    )

    serializer_class = RoleSerializer

    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):

        role = serializer.save()

        create_audit_log(
            self.request.user,
            "CREATE",
            "ROLES",
            f"Created role {role.name}.",
            self.request,
            role.id,
        )

    def perform_update(self, serializer):

        role = serializer.save()

        create_audit_log(
            self.request.user,
            "UPDATE",
            "ROLES",
            f"Updated role {role.name}.",
            self.request,
            role.id,
        )

    def perform_destroy(self, instance):

        if instance.is_system:

            raise serializers.ValidationError(
                "System roles cannot be deleted."
            )

        instance.delete()


# ==========================================================
# PERMISSION VIEWSET
# ==========================================================

class PermissionViewSet(viewsets.ModelViewSet):

    queryset = Permission.objects.all().order_by(
        "module",
        "name",
    )

    serializer_class = PermissionSerializer

    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):

        permission = serializer.save()

        create_audit_log(
            self.request.user,
            "CREATE",
            "PERMISSIONS",
            f"Created permission {permission.code}.",
            self.request,
            permission.id,
        )


# ==========================================================
# USER ROLE VIEWSET
# ==========================================================

class UserRoleViewSet(viewsets.ModelViewSet):

    queryset = UserRole.objects.select_related(
        "user",
        "role",
        "assigned_by",
    ).all()

    serializer_class = UserRoleSerializer

    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):

        assignment = serializer.save()

        create_audit_log(
            self.request.user,
            "CREATE",
            "ROLES",
            (
                f"Assigned role "
                f"{assignment.role.name} "
                f"to {assignment.user.username}."
            ),
            self.request,
            assignment.id,
        )


# ==========================================================
# ROLE PERMISSION VIEWSET
# ==========================================================

class RolePermissionViewSet(viewsets.ModelViewSet):

    queryset = RolePermission.objects.select_related(
        "role",
        "permission",
    ).all()

    serializer_class = RolePermissionSerializer

    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):

        role_permission = serializer.save()

        create_audit_log(
            self.request.user,
            "CREATE",
            "PERMISSIONS",
            (
                f"Assigned permission "
                f"{role_permission.permission.code} "
                f"to role "
                f"{role_permission.role.name}."
            ),
            self.request,
            role_permission.id,
        )


# ==========================================================
# NOTIFICATION VIEWSET
# ==========================================================

class NotificationViewSet(viewsets.ModelViewSet):

    serializer_class = NotificationSerializer

    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        if self.request.user.is_staff:

            return Notification.objects.all().order_by(
                "-created_at"
            )

        return Notification.objects.filter(
            recipient=self.request.user
        ).order_by(
            "-created_at"
        )

    @action(
        detail=True,
        methods=["post"],
    )
    def mark_read(self, request, pk=None):

        notification = self.get_object()

        notification.mark_as_read()

        return Response(
            {
                "message": "Notification marked as read."
            }
        )

    @action(
        detail=True,
        methods=["post"],
    )
    def mark_unread(self, request, pk=None):

        notification = self.get_object()

        notification.mark_as_unread()

        return Response(
            {
                "message": "Notification marked as unread."
            }
        )

    @action(
        detail=False,
        methods=["post"],
    )
    def mark_all_read(self, request):

        Notification.objects.filter(
            recipient=request.user,
            is_read=False,
        ).update(
            is_read=True,
            read_at=timezone.now(),
        )

        return Response(
            {
                "message": (
                    "All notifications marked as read."
                )
            }
        )


# ==========================================================
# AUDIT LOG VIEWSET
# ==========================================================

class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = AuditLog.objects.select_related(
        "user"
    ).all()

    serializer_class = AuditLogSerializer

    permission_classes = [IsAdminUser]

    def get_queryset(self):

        queryset = super().get_queryset()

        action_name = self.request.query_params.get(
            "action"
        )

        module = self.request.query_params.get(
            "module"
        )

        username = self.request.query_params.get(
            "username"
        )

        if action_name:
            queryset = queryset.filter(
                action=action_name
            )

        if module:
            queryset = queryset.filter(
                module=module
            )

        if username:
            queryset = queryset.filter(
                user__username__icontains=username
            )

        return queryset.order_by(
            "-timestamp"
        )


# ==========================================================
# LOGIN ATTEMPT VIEWSET
# ==========================================================

class LoginAttemptViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = LoginAttempt.objects.all()

    serializer_class = LoginAttemptSerializer

    permission_classes = [IsAdminUser]

    def get_queryset(self):

        queryset = super().get_queryset()

        username = self.request.query_params.get(
            "username"
        )

        success = self.request.query_params.get(
            "success"
        )

        if username:

            queryset = queryset.filter(
                username__icontains=username
            )

        if success in ["true", "false"]:

            queryset = queryset.filter(
                success=success == "true"
            )

        return queryset.order_by(
            "-attempt_time"
        )


# ==========================================================
# USER SESSION VIEWSET
# ==========================================================

class UserSessionViewSet(viewsets.ReadOnlyModelViewSet):

    serializer_class = UserSessionSerializer

    permission_classes = [IsAuthenticated]

    def get_queryset(self):

        if self.request.user.is_staff:

            return UserSession.objects.select_related(
                "user"
            ).all().order_by(
                "-login_time"
            )

        return UserSession.objects.filter(
            user=self.request.user
        ).order_by(
            "-login_time"
        )

    @action(
        detail=True,
        methods=["post"],
    )
    def terminate(self, request, pk=None):

        session = self.get_object()

        session.end_session()

        create_audit_log(
            request.user,
            "LOGOUT",
            "SECURITY",
            "User session terminated.",
            request,
            session.id,
        )

        return Response(
            {
                "message": "Session terminated."
            }
        )


# ==========================================================
# SYSTEM SETTING VIEWSET
# ==========================================================

class SystemSettingViewSet(viewsets.ModelViewSet):

    queryset = SystemSetting.objects.all().order_by(
        "-updated_at"
    )

    serializer_class = SystemSettingSerializer

    permission_classes = [IsAdminUser]

    def perform_create(self, serializer):

        setting = serializer.save()

        create_audit_log(
            self.request.user,
            "CREATE",
            "SETTINGS",
            "System setting created.",
            self.request,
            setting.id,
        )

    def perform_update(self, serializer):

        setting = serializer.save()

        create_audit_log(
            self.request.user,
            "UPDATE",
            "SETTINGS",
            "System setting updated.",
            self.request,
            setting.id,
        )

    @action(
        detail=False,
        methods=["get"],
    )
    def active(self, request):

        setting = SystemSetting.objects.filter(
            is_active=True
        ).first()

        if not setting:

            return Response(
                {
                    "detail": (
                        "No active system setting exists."
                    )
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(
            SystemSettingSerializer(
                setting
            ).data
        )