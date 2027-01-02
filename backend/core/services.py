
import os
from datetime import timedelta

from django.contrib.auth import authenticate
from django.contrib.auth.hashers import check_password
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from .models import (
    APIKey,
    BackupHistory,
    FileAttachment,
    SystemAnnouncement,
    User,
    Role,
    Permission,
    UserRole,
    RolePermission,
    AuditLog,
    ActivityLog,
    Notification,
    UserSession,
    SMSProvider,
    LoginAttempt,
    PasswordHistory,
    SystemSetting,
)


# ==========================================================
# Authentication Service
# ==========================================================

class AuthenticationService:

    @staticmethod
    def authenticate_user(username, password):

        user = authenticate(
            username=username,
            password=password,
        )

        if not user:
            return None

        if user.is_locked:
            raise ValidationError(
                "This account has been locked."
            )

        if not user.is_active:
            raise ValidationError(
                "This account is inactive."
            )

        return user

    @staticmethod
    def record_login_attempt(
        username,
        success,
        ip_address=None,
        browser="",
        operating_system="",
        failure_reason="",
    ):

        return LoginAttempt.objects.create(
            username=username,
            success=success,
            ip_address=ip_address,
            browser=browser,
            operating_system=operating_system,
            failure_reason=failure_reason,
        )

    @staticmethod
    def successful_login(
        user,
        session_key,
        ip_address=None,
        browser="",
        operating_system="",
        device="",
    ):

        user.reset_failed_login()

        return UserSession.objects.create(
            user=user,
            session_key=session_key,
            ip_address=ip_address,
            browser=browser,
            operating_system=operating_system,
            device=device,
        )

    @staticmethod
    def failed_login(user):

        if user:
            user.increment_failed_login()

    @staticmethod
    def logout(session_key):

        session = UserSession.objects.filter(
            session_key=session_key,
            is_active=True,
        ).first()

        if session:
            session.end_session()

        return session

    @staticmethod
    @transaction.atomic
    def change_password(
        user,
        old_password,
        new_password,
    ):

        if not user.check_password(old_password):
            raise ValidationError(
                "Current password is incorrect."
            )

        # Enforce the configured password policy.
        PasswordPolicyService.validate(new_password)

        # Prevent reuse of previous passwords.
        history = PasswordHistory.objects.filter(
            user=user,
        )

        for item in history.iterator():

            if check_password(
                new_password,
                item.password,
            ):
                raise ValidationError(
                    "You cannot reuse an old password."
                )

        user.set_password(new_password)

        user.last_password_change = timezone.now()

        # signals.py records the previous password hash.
        # Do not create another PasswordHistory record here.
        user.save()

        return user


# ==========================================================
# Role Service
# ==========================================================

class RoleService:

    @staticmethod
    @transaction.atomic
    def assign_role(
        user,
        role,
        assigned_by=None,
    ):

        if not role.is_active:
            raise ValidationError(
                "Cannot assign an inactive role."
            )

        user_role, created = UserRole.objects.get_or_create(
            user=user,
            role=role,
            defaults={
                "assigned_by": assigned_by,
                "is_active": True,
            },
        )

        if not created and not user_role.is_active:

            user_role.is_active = True
            user_role.assigned_by = assigned_by

            user_role.save(
                update_fields=[
                    "is_active",
                    "assigned_by",
                ]
            )

        return user_role

    @staticmethod
    @transaction.atomic
    def remove_role(user, role):

        assignment = UserRole.objects.filter(
            user=user,
            role=role,
            is_active=True,
        ).first()

        if assignment:

            assignment.is_active = False

            assignment.save(
                update_fields=["is_active"]
            )

        return assignment

    @staticmethod
    @transaction.atomic
    def replace_roles(
        user,
        roles,
        assigned_by=None,
    ):

        # Remove duplicate role objects.
        unique_roles = {
            role.pk: role
            for role in roles
        }

        # Deactivate existing assignments.
        UserRole.objects.filter(
            user=user,
        ).update(
            is_active=False,
        )

        assignments = []

        for role in unique_roles.values():

            assignment = RoleService.assign_role(
                user=user,
                role=role,
                assigned_by=assigned_by,
            )

            assignments.append(assignment)

        return assignments

    @staticmethod
    def get_user_roles(user):

        return Role.objects.filter(
            users__user=user,
            users__is_active=True,
            is_active=True,
        ).distinct()


# ==========================================================
# Permission Service
# ==========================================================

class PermissionService:

    @staticmethod
    def get_user_permissions(user):

        if not user or not user.is_authenticated or not user.is_active:
            return Permission.objects.none()

        if user.is_superuser:

            return Permission.objects.filter(
                is_active=True,
            )

        return Permission.objects.filter(
            permission_roles__role__users__user=user,
            permission_roles__role__users__is_active=True,
            permission_roles__role__is_active=True,
            is_active=True,
        ).distinct()

    @staticmethod
    def has_permission(user, permission_code):

        return PermissionService.get_user_permissions(
            user
        ).filter(
            code=permission_code,
        ).exists()

    @staticmethod
    @transaction.atomic
    def grant_permission(role, permission):

        if not role.is_active:
            raise ValidationError(
                "Cannot grant permissions to an inactive role."
            )

        if not permission.is_active:
            raise ValidationError(
                "Cannot grant an inactive permission."
            )

        role_permission, _ = RolePermission.objects.get_or_create(
            role=role,
            permission=permission,
        )

        return role_permission

    @staticmethod
    @transaction.atomic
    def revoke_permission(role, permission):

        return RolePermission.objects.filter(
            role=role,
            permission=permission,
        ).delete()

    @staticmethod
    def get_role_permissions(role):

        return Permission.objects.filter(
            permission_roles__role=role,
            permission_roles__role__is_active=True,
            is_active=True,
        ).distinct()


# ==========================================================
# Audit Service
# ==========================================================

class AuditService:

    @staticmethod
    def log(
        user,
        action,
        module,
        description,
        object_id="",
        ip_address=None,
        user_agent="",
    ):

        return AuditLog.objects.create(
            user=user,
            action=action,
            module=module,
            description=description,
            object_id=str(object_id),
            ip_address=ip_address,
            user_agent=user_agent,
        )

    @staticmethod
    def log_login(user, ip_address=None, user_agent=""):

        return AuditService.log(
            user=user,
            action="LOGIN",
            module="Authentication",
            description=f"{user.username} logged in.",
            ip_address=ip_address,
            user_agent=user_agent,
        )

    @staticmethod
    def log_logout(user, ip_address=None, user_agent=""):

        return AuditService.log(
            user=user,
            action="LOGOUT",
            module="Authentication",
            description=f"{user.username} logged out.",
            ip_address=ip_address,
            user_agent=user_agent,
        )

    @staticmethod
    def log_create(
        user,
        module,
        object_id,
        description,
        ip_address=None,
        user_agent="",
    ):

        return AuditService.log(
            user=user,
            action="CREATE",
            module=module,
            description=description,
            object_id=object_id,
            ip_address=ip_address,
            user_agent=user_agent,
        )

    @staticmethod
    def log_update(
        user,
        module,
        object_id,
        description,
        ip_address=None,
        user_agent="",
    ):

        return AuditService.log(
            user=user,
            action="UPDATE",
            module=module,
            description=description,
            object_id=object_id,
            ip_address=ip_address,
            user_agent=user_agent,
        )

    @staticmethod
    def log_delete(
        user,
        module,
        object_id,
        description,
        ip_address=None,
        user_agent="",
    ):

        return AuditService.log(
            user=user,
            action="DELETE",
            module=module,
            description=description,
            object_id=object_id,
            ip_address=ip_address,
            user_agent=user_agent,
        )


# ==========================================================
# Activity Service
# ==========================================================

class ActivityService:

    @staticmethod
    def log(
        user,
        module,
        action,
        description,
        object_type="",
        object_id="",
    ):

        return ActivityLog.objects.create(
            user=user,
            module=module,
            action=action,
            description=description,
            object_type=object_type,
            object_id=str(object_id),
        )

    @staticmethod
    def record(
        user,
        module,
        action,
        description,
        instance=None,
    ):

        object_type = ""
        object_id = ""

        if instance:

            object_type = instance.__class__.__name__
            object_id = instance.pk

        return ActivityService.log(
            user=user,
            module=module,
            action=action,
            description=description,
            object_type=object_type,
            object_id=object_id,
        )


# ==========================================================
# Notification Service
# ==========================================================

class NotificationService:

    @staticmethod
    def send(
        recipient,
        title,
        message,
        priority="MEDIUM",
    ):

        return Notification.objects.create(
            recipient=recipient,
            title=title,
            message=message,
            priority=priority,
        )

    @staticmethod
    def broadcast(
        recipients,
        title,
        message,
        priority="MEDIUM",
    ):

        notifications = []

        for recipient in recipients:

            notifications.append(
                Notification.objects.create(
                    recipient=recipient,
                    title=title,
                    message=message,
                    priority=priority,
                )
            )

        return notifications

    @staticmethod
    def mark_as_read(notification):

        notification.mark_as_read()

        return notification

    @staticmethod
    def mark_all_as_read(user):

        now = timezone.now()

        updated_count = Notification.objects.filter(
            recipient=user,
            is_read=False,
        ).update(
            is_read=True,
            read_at=now,
        )

        return updated_count

    @staticmethod
    def unread(user):

        return Notification.objects.filter(
            recipient=user,
            is_read=False,
        ).order_by("-created_at")


# ==========================================================
# Email Service
# ==========================================================

class EmailService:

    @staticmethod
    def send_email(
        subject,
        message,
        recipients,
        from_email=None,
        fail_silently=False,
    ):

        if from_email is None:
            from_email = settings.DEFAULT_FROM_EMAIL

        return send_mail(
            subject=subject,
            message=message,
            from_email=from_email,
            recipient_list=recipients,
            fail_silently=fail_silently,
        )

    @staticmethod
    def send_template(
        template,
        recipients,
        context=None,
    ):

        subject = template.subject
        body = template.body

        if context:

            for key, value in context.items():

                placeholder = "{{" + key + "}}"

                body = body.replace(
                    placeholder,
                    str(value),
                )

                subject = subject.replace(
                    placeholder,
                    str(value),
                )

        return EmailService.send_email(
            subject=subject,
            message=body,
            recipients=recipients,
        )


# ==========================================================
# SMS Service
# ==========================================================

class SMSService:

    @staticmethod
    def send_sms(phone_number, message):

        provider = SMSProvider.objects.filter(
            is_active=True,
            is_default=True,
        ).first()

        if provider is None:

            raise ValidationError(
                "No active SMS provider configured."
            )

        # Gateway integration is still required.
        # This method does not actually send an SMS yet.

        return {
            "provider": provider.provider,
            "phone_number": phone_number,
            "message": message,
            "status": "pending_integration",
        }

    @staticmethod
    def send_bulk_sms(phone_numbers, message):

        results = []

        for phone in phone_numbers:

            results.append(
                SMSService.send_sms(
                    phone_number=phone,
                    message=message,
                )
            )


        return results


# ==========================================================
# User Service
# ==========================================================

class UserService:

    @staticmethod
    @transaction.atomic
    def create_user(
        username,
        email,
        password,
        first_name="",
        last_name="",
        **extra_fields,
    ):

        PasswordPolicyService.validate(password)

        # User creation signal automatically creates:
        # 1. UserPreference
        # 2. Initial PasswordHistory
        # 3. AuditLog

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            **extra_fields,
        )

        return user

    @staticmethod
    def activate_user(user):

        user.is_active = True

        user.save(
            update_fields=["is_active"]
        )

        return user

    @staticmethod
    def deactivate_user(user):

        user.is_active = False

        user.save(
            update_fields=["is_active"]
        )

        return user

    @staticmethod
    def lock_user(user):

        user.is_locked = True

        user.save(
            update_fields=["is_locked"]
        )

        return user

    @staticmethod
    def unlock_user(user):

        user.is_locked = False
        user.failed_login_attempts = 0

        user.save(
            update_fields=[
                "is_locked",
                "failed_login_attempts",
            ]
        )

        return user

    @staticmethod
    @transaction.atomic
    def update_profile(user, **data):

        for field, value in data.items():

            if hasattr(user, field):
                setattr(user, field, value)

        user.save()

        return user


# ==========================================================
# Session Service
# ==========================================================

class SessionService:

    @staticmethod
    def active_sessions(user):

        return UserSession.objects.filter(
            user=user,
            is_active=True,
        )

    @staticmethod
    def terminate_session(session_key):

        session = UserSession.objects.filter(
            session_key=session_key,
            is_active=True,
        ).first()

        if session:
            session.end_session()

        return session

    @staticmethod
    def terminate_all_sessions(user):

        now = timezone.now()

        return UserSession.objects.filter(
            user=user,
            is_active=True,
        ).update(
            is_active=False,
            logout_time=now,
            last_activity=now,
        )

    @staticmethod
    def cleanup_expired(days=30):

        cutoff = timezone.now() - timedelta(days=days)
        now = timezone.now()

        return UserSession.objects.filter(
            last_activity__lt=cutoff,
            is_active=True,
        ).update(
            is_active=False,
            logout_time=now,
            last_activity=now,
        )


# ==========================================================
# System Setting Service
# ==========================================================

class SystemSettingService:

    @staticmethod
    def get_active():

        return SystemSetting.objects.filter(
            is_active=True,
        ).first()

    @staticmethod
    @transaction.atomic
    def update_active(**kwargs):

        setting = SystemSettingService.get_active()

        if setting is None:

            raise ValidationError(
                "No active system setting found."
            )

        for field, value in kwargs.items():

            if hasattr(setting, field):
                setattr(setting, field, value)

        setting.save()

        return setting

    @staticmethod
    @transaction.atomic
    def create_default(
        school_name,
        school_code,
        **kwargs,
    ):

        if SystemSetting.objects.filter(
            is_active=True,
        ).exists():

            raise ValidationError(
                "An active system setting already exists."
            )

        return SystemSetting.objects.create(
            school_name=school_name,
            school_code=school_code,
            is_active=True,
            **kwargs,
        )


# ==========================================================
# API Key Service
# ==========================================================

class APIKeyService:

    @staticmethod
    def create_api_key(
        name,
        service,
        api_key,
        api_secret="",
        endpoint="",
    ):

        return APIKey.objects.create(
            name=name,
            service=service,
            api_key=api_key,
            api_secret=api_secret,
            endpoint=endpoint,
            is_active=True,
        )

    @staticmethod
    def get_active(service):

        return APIKey.objects.filter(
            service=service,
            is_active=True,
        ).first()

    @staticmethod
    def deactivate(api_key):

        api_key.is_active = False

        api_key.save(
            update_fields=["is_active"]
        )

        return api_key

    @staticmethod
    def activate(api_key):

        api_key.is_active = True

        api_key.save(
            update_fields=["is_active"]
        )

        return api_key


# ==========================================================
# Backup Service
# ==========================================================

class BackupService:

    @staticmethod
    def record_backup(
        backup_type,
        file_name,
        file_path,
        file_size,
        created_by=None,
        status="SUCCESS",
    ):

        return BackupHistory.objects.create(
            backup_type=backup_type,
            file_name=file_name,
            file_path=file_path,
            file_size=file_size,
            status=status,
            created_by=created_by,
        )

    @staticmethod
    def latest():

        return BackupHistory.objects.order_by(
            "-created_at"
        ).first()

    @staticmethod
    def successful_backups():

        return BackupHistory.objects.filter(
            status="SUCCESS",
        ).order_by("-created_at")

    @staticmethod
    def failed_backups():

        return BackupHistory.objects.filter(
            status="FAILED",
        ).order_by("-created_at")


# ==========================================================
# File Attachment Service
# ==========================================================

class FileAttachmentService:

    @staticmethod
    def upload(
        uploaded_by,
        file,
        description="",
    ):

        return FileAttachment.objects.create(
            uploaded_by=uploaded_by,
            file=file,
            file_name=os.path.basename(file.name),
            file_type=getattr(file, "content_type", ""),
            file_size=file.size,
            description=description,
        )

    @staticmethod
    def get_user_files(user):

        return FileAttachment.objects.filter(
            uploaded_by=user,
        ).order_by("-uploaded_at")

    @staticmethod
    def delete(file_attachment):

        file_attachment.delete()

        return True


# ==========================================================
# System Announcement Service
# ==========================================================

class AnnouncementService:

    @staticmethod
    def create(
        title,
        message,
        start_date,
        end_date,
        created_by,
    ):

        return SystemAnnouncement.objects.create(
            title=title,
            message=message,
            start_date=start_date,
            end_date=end_date,
            created_by=created_by,
            is_active=True,
        )

    @staticmethod
    def active():

        now = timezone.now()

        return SystemAnnouncement.objects.filter(
            is_active=True,
            start_date__lte=now,
            end_date__gte=now,
        ).order_by("-start_date")

    @staticmethod
    def deactivate(announcement):

        announcement.is_active = False

        announcement.save(
            update_fields=["is_active"]
        )

        return announcement

    @staticmethod
    def activate(announcement):

        announcement.is_active = True

        announcement.save(
            update_fields=["is_active"]
        )

        return announcement


# ==========================================================
# Dashboard Service
# ==========================================================

class DashboardService:

    @staticmethod
    def statistics():

        return {
            "total_users": User.objects.count(),

            "active_users": User.objects.filter(
                is_active=True
            ).count(),

            "locked_users": User.objects.filter(
                is_locked=True
            ).count(),

            "roles": Role.objects.count(),

            "permissions": Permission.objects.count(),

            "notifications": Notification.objects.count(),

            "unread_notifications": Notification.objects.filter(
                is_read=False
            ).count(),

            "active_sessions": UserSession.objects.filter(
                is_active=True
            ).count(),

            "login_attempts": LoginAttempt.objects.count(),

            "audit_logs": AuditLog.objects.count(),
        }

    @staticmethod
    def user_summary(user):

        return {
            "roles": RoleService.get_user_roles(user).count(),

            "permissions": PermissionService.get_user_permissions(
                user
            ).count(),

            "active_sessions": UserSession.objects.filter(
                user=user,
                is_active=True,
            ).count(),

            "notifications": Notification.objects.filter(
                recipient=user,
            ).count(),

            "unread_notifications": Notification.objects.filter(
                recipient=user,
                is_read=False,
            ).count(),
        }


# ==========================================================
# Password Policy Service
# ==========================================================

class PasswordPolicyService:

    MINIMUM_LENGTH = 8

    @staticmethod
    def validate(password):

        if not isinstance(password, str):
            raise ValidationError(
                "A valid password is required."
            )

        if len(password) < PasswordPolicyService.MINIMUM_LENGTH:

            raise ValidationError(
                f"Password must contain at least "
                f"{PasswordPolicyService.MINIMUM_LENGTH} characters."
            )

        if not any(c.isupper() for c in password):

            raise ValidationError(
                "Password must contain at least one uppercase letter."
            )

        if not any(c.islower() for c in password):

            raise ValidationError(
                "Password must contain at least one lowercase letter."
            )

        if not any(c.isdigit() for c in password):

            raise ValidationError(
                "Password must contain at least one digit."
            )

        special_characters = "!@#$%^&*()-_=+[]{}|;:,.<>?/"

        if not any(c in special_characters for c in password):

            raise ValidationError(
                "Password must contain at least one special character."
            )

        return True


# ==========================================================
# System Health Service
# ==========================================================

class SystemHealthService:

    @staticmethod
    def status():

        active_setting = SystemSetting.objects.filter(
            is_active=True
        ).exists()

        return {
            "database": "OK",

            "system_setting": active_setting,

            "active_users": User.objects.filter(
                is_active=True
            ).count(),

            "active_sessions": UserSession.objects.filter(
                is_active=True
            ).count(),

            "backup_available": BackupHistory.objects.exists(),

            "announcement_count": SystemAnnouncement.objects.filter(
                is_active=True
            ).count(),
        }


# ==========================================================
# Maintenance Service
# ==========================================================

class MaintenanceService:

    @staticmethod
    def remove_old_login_attempts(days=90):

        cutoff = timezone.now() - timedelta(days=days)

        deleted, _ = LoginAttempt.objects.filter(
            attempt_time__lt=cutoff
        ).delete()

        return deleted

    @staticmethod
    def remove_old_audit_logs(days=365):

        cutoff = timezone.now() - timedelta(days=days)

        deleted, _ = AuditLog.objects.filter(
            timestamp__lt=cutoff
        ).delete()

        return deleted

    @staticmethod
    def remove_read_notifications(days=180):

        cutoff = timezone.now() - timedelta(days=days)

        deleted, _ = Notification.objects.filter(
            is_read=True,
            read_at__lt=cutoff,
        ).delete()

        return deleted

    @staticmethod
    def deactivate_expired_announcements():

        now = timezone.now()

        return SystemAnnouncement.objects.filter(
            is_active=True,
            end_date__lt=now,
        ).update(
            is_active=False
        )


# ==========================================================
# Utility Service
# ==========================================================

class UtilityService:

    @staticmethod
    def current_system_setting():

        return SystemSetting.objects.filter(
            is_active=True
        ).first()

    @staticmethod
    def current_academic_year():

        setting = UtilityService.current_system_setting()

        if setting:
            return setting.academic_year

        return None

    @staticmethod
    def school_name():

        setting = UtilityService.current_system_setting()

        if setting:
            return setting.school_name

        return ""

    @staticmethod
    def school_code():

        setting = UtilityService.current_system_setting()

        if setting:
            return setting.school_code

        return ""


# ==========================================================
# Report Service
# ==========================================================

class ReportService:

    @staticmethod
    def user_statistics():

        return {
            "total": User.objects.count(),

            "active": User.objects.filter(
                is_active=True
            ).count(),

            "inactive": User.objects.filter(
                is_active=False
            ).count(),

            "locked": User.objects.filter(
                is_locked=True
            ).count(),

            "staff": User.objects.filter(
                is_staff=True
            ).count(),

            "superusers": User.objects.filter(
                is_superuser=True
            ).count(),
        }

    @staticmethod
    def audit_statistics():

        return {
            "total_logs": AuditLog.objects.count(),

            "today": AuditLog.objects.filter(
                timestamp__date=timezone.now().date()
            ).count(),

            "logins": AuditLog.objects.filter(
                action="LOGIN"
            ).count(),

            "updates": AuditLog.objects.filter(
                action="UPDATE"
            ).count(),

            "deletes": AuditLog.objects.filter(
                action="DELETE"
            ).count(),
        }

    @staticmethod
    def notification_statistics():

        return {
            "total": Notification.objects.count(),

            "read": Notification.objects.filter(
                is_read=True
            ).count(),

            "unread": Notification.objects.filter(
                is_read=False
            ).count(),
        }


# ==========================================================
# Security Service
# ==========================================================

class SecurityService:

    @staticmethod
    def unlock_all_users():

        return User.objects.filter(
            is_locked=True
        ).update(
            is_locked=False,
            failed_login_attempts=0,
        )

    @staticmethod
    def lock_user(user):

        user.is_locked = True

        user.save(
            update_fields=["is_locked"]
        )

        return user

    @staticmethod
    def reset_failed_attempts(user):

        user.failed_login_attempts = 0

        user.save(
            update_fields=["failed_login_attempts"]
        )

        return user

    @staticmethod
    def active_login_attempts():

        return LoginAttempt.objects.filter(
            success=False
        ).order_by("-attempt_time")


# ==========================================================
# Permission Cache Service
# ==========================================================

class PermissionCacheService:

    @staticmethod
    def permissions(user):

        return list(
            PermissionService.get_user_permissions(
                user
            ).values_list(
                "code",
                flat=True,
            )
        )

    @staticmethod
    def roles(user):

        return list(
            RoleService.get_user_roles(
                user
            ).values_list(
                "code",
                flat=True,
            )
        )


# ==========================================================
# Core Service
# ==========================================================

class CoreService:
    """
    Central access point for all core services.
    """

    authentication = AuthenticationService
    users = UserService
    roles = RoleService
    permissions = PermissionService
    audit = AuditService
    activity = ActivityService
    notification = NotificationService
    email = EmailService
    sms = SMSService
    session = SessionService
    system = SystemSettingService
    api = APIKeyService
    backup = BackupService
    announcement = AnnouncementService
    files = FileAttachmentService
    dashboard = DashboardService
    maintenance = MaintenanceService
    security = SecurityService
    reports = ReportService
    password = PasswordPolicyService
    utilities = UtilityService
    system_health = SystemHealthService


# ==========================================================
# Module Exports
# ==========================================================

__all__ = [
    "AuthenticationService",
    "UserService",
    "RoleService",
    "PermissionService",
    "AuditService",
    "ActivityService",
    "NotificationService",
    "EmailService",
    "SMSService",
    "SessionService",
    "SystemSettingService",
    "APIKeyService",
    "BackupService",
    "FileAttachmentService",
    "AnnouncementService",
    "DashboardService",
    "MaintenanceService",
    "PasswordPolicyService",
    "SecurityService",
    "ReportService",
    "PermissionCacheService",
    "UtilityService",
    "SystemHealthService",
    "CoreService",
]
