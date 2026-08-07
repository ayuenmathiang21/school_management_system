from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
from django.utils import timezone


# ==========================================================
# User
# ==========================================================

class User(AbstractUser):

    GENDER_CHOICES = (
        ("M", "Male"),
        ("F", "Female"),
        ("O", "Other"),
    )

    phone = models.CharField(
        max_length=20,
        blank=True,
    )

    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        blank=True,
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True,
    )

    profile_photo = models.ImageField(
        upload_to="users/profile_photos/",
        null=True,
        blank=True,
    )

    employee_number = models.CharField(
        max_length=30,
        blank=True,
        unique=True,
        null=True,
    )

    last_password_change = models.DateTimeField(
        null=True,
        blank=True,
    )

    email_verified = models.BooleanField(
        default=False,
    )

    phone_verified = models.BooleanField(
        default=False,
    )

    must_change_password = models.BooleanField(
        default=False,
    )

    is_locked = models.BooleanField(
        default=False,
    )

    failed_login_attempts = models.PositiveIntegerField(
        default=0,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["username"]
        verbose_name = "User"
        verbose_name_plural = "Users"
        indexes = [
        models.Index(fields=["username"]),
        models.Index(fields=["email"]),
        models.Index(fields=["employee_number"]),
        models.Index(fields=["is_active"]),
        models.Index(fields=["created_at"]),]

    def __str__(self):
        return self.get_full_name() or self.username
        # ==========================================================
    # Helper Methods
    # ==========================================================

    def get_full_name_or_username(self):
        """
        Return the user's full name if available,
        otherwise return the username.
        """
        full_name = self.get_full_name().strip()

        if full_name:
            return full_name

        return self.username

    def get_roles(self):
        """
        Return all active roles assigned to the user.
        """
        return Role.objects.filter(
            users__user=self,
            users__is_active=True,
        )

    def has_role(self, role_code):
        """
        Check whether the user has a given role.
        """
        return self.get_roles().filter(
            code=role_code,
            is_active=True,
        ).exists()

    def get_permissions(self):
        """
        Return all permissions granted through roles.
        """
        return Permission.objects.filter(
            permission_roles__role__users__user=self,
            permission_roles__role__users__is_active=True,
            is_active=True,
        ).distinct()

    def has_permission(self, permission_code):
        """
        Check whether the user has a permission.
        """

        if self.is_superuser:
            return True

        return self.get_permissions().filter(
            code=permission_code,
        ).exists()

    def increment_failed_login(self):
        """
        Increase failed login counter.
        Lock account after 5 failures.
        """

        self.failed_login_attempts += 1

        if self.failed_login_attempts >= 5:
            self.is_locked = True

        self.save(
            update_fields=[
                "failed_login_attempts",
                "is_locked",
            ]
        )

    def reset_failed_login(self):
        """
        Reset failed login attempts after successful login.
        """

        self.failed_login_attempts = 0

        self.is_locked = False

        self.last_login = timezone.now()

        self.save(
            update_fields=[
                "failed_login_attempts",
                "is_locked",
                "last_login",
            ]
        )

    def clean(self):

        if self.email:
           self.email = self.email.lower()

        super().clean()


# ==========================================================
# Role
# ==========================================================

class Role(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    code = models.CharField(
        max_length=50,
        unique=True,
    )

    description = models.TextField(
        blank=True,
    )

    is_system = models.BooleanField(
        default=False,
        help_text="System roles cannot be deleted.",
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Role"
        verbose_name_plural = "Roles"
        indexes = [
        models.Index(fields=["code"]),
        models.Index(fields=["is_active"]),]

    def __str__(self):
        return self.name

    def clean(self):

        self.code = self.code.upper()

        super().clean()


# ==========================================================
# Permission
# ==========================================================

class Permission(models.Model):

    MODULE_CHOICES = (
        ("CORE", "Core"),
        ("STUDENTS", "Students"),
        ("TEACHERS", "Teachers"),
        ("ACADEMICS", "Academics"),
        ("ATTENDANCE", "Attendance"),
        ("EXAMINATION", "Examination"),
        ("FEES", "Fees"),
        ("LIBRARY", "Library"),
        ("TRANSPORT", "Transport"),
        ("HOSTEL", "Hostel"),
        ("HR", "Human Resource"),
        ("REPORTS", "Reports"),
        ("SETTINGS", "Settings"),
    )

    module = models.CharField(
        max_length=50,
        choices=MODULE_CHOICES,
    )

    name = models.CharField(
        max_length=150,
    )

    code = models.CharField(
        max_length=100,
        unique=True,
        help_text="Example: students.create",
    )

    description = models.TextField(
        blank=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["module", "name"]
        verbose_name = "Permission"
        verbose_name_plural = "Permissions"

        indexes = [
        models.Index(fields=["module"]),
        models.Index(fields=["code"]),
    ]

    def __str__(self):
        return f"{self.module} - {self.name}"


# ==========================================================
# Role Permission
# ==========================================================

class RolePermission(models.Model):

    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="role_permissions",
    )

    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name="permission_roles",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        constraints = [
             models.UniqueConstraint(
                 fields=["role", "permission"],
                 name="unique_role_permission",)]

        verbose_name = "Role Permission"
        verbose_name_plural = "Role Permissions"

    def __str__(self):
        return f"{self.role} -> {self.permission.code}"


# ==========================================================
# User Role
# ==========================================================

class UserRole(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assigned_roles",
    )

    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name="users",
    )

    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="role_assignments",
        null=True,
        blank=True,
    )

    assigned_at = models.DateTimeField(
        auto_now_add=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "role"],
                name="unique_user_role",)]

        verbose_name = "User Role"
        verbose_name_plural = "User Roles"

    def __str__(self):
        return f"{self.user.username} -> {self.role.name}"

# ==========================================================
# Audit Log
# ==========================================================

class AuditLog(models.Model):

    ACTION_CHOICES = (
        ("CREATE", "Create"),
        ("UPDATE", "Update"),
        ("DELETE", "Delete"),
        ("LOGIN", "Login"),
        ("LOGOUT", "Logout"),
        ("EXPORT", "Export"),
        ("IMPORT", "Import"),
        ("APPROVE", "Approve"),
        ("REJECT", "Reject"),
        ("OTHER", "Other"),
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_logs",
    )

    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES,
    )

    module = models.CharField(
        max_length=100,
    )

    object_id = models.CharField(
        max_length=100,
        blank=True,
    )

    description = models.TextField()

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    user_agent = models.TextField(
        blank=True,
    )

    timestamp = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-timestamp"]
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"

        indexes = [
        models.Index(fields=["user"]),
        models.Index(fields=["module"]),
        models.Index(fields=["action"]),
        models.Index(fields=["timestamp"]),
    ]

    def __str__(self):
        username = self.user.username if self.user else "System"
        return f"{username} - {self.action} - {self.module}"
    @property
    def username(self):

        if self.user:
            return self.user.username

        return "System"
    
# ==========================================================
# User Session
# ==========================================================

class UserSession(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sessions",
    )

    session_key = models.CharField(
        max_length=255,
        unique=True,
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    browser = models.CharField(
        max_length=255,
        blank=True,
    )

    operating_system = models.CharField(
        max_length=255,
        blank=True,
    )

    device = models.CharField(
        max_length=255,
        blank=True,
    )

    login_time = models.DateTimeField(
        auto_now_add=True,
    )

    logout_time = models.DateTimeField(
        null=True,
        blank=True,
    )

    last_activity = models.DateTimeField(
        default=timezone.now,
    )

    is_active = models.BooleanField(
        default=True,
    )

    class Meta:
        ordering = ["-login_time"]
        verbose_name = "User Session"
        verbose_name_plural = "User Sessions"

        indexes = [
        models.Index(fields=["user"]),
        models.Index(fields=["session_key"]),
        models.Index(fields=["is_active"]),
    ]

    def __str__(self):
        return f"{self.user.username} ({self.login_time})"
    def end_session(self):

        self.logout_time = timezone.now()

        self.last_activity = timezone.now()

        self.is_active = False

        self.save(
            update_fields=[
                "logout_time",
                "last_activity",
                "is_active",
            ]
        )

    def update_activity(self):

        self.last_activity = timezone.now()

        self.save(
            update_fields=[
                "last_activity",
            ]
        )
    
# ==========================================================
# Login Attempt
# ==========================================================

class LoginAttempt(models.Model):

    username = models.CharField(
        max_length=150,
    )

    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True,
    )

    browser = models.CharField(
        max_length=255,
        blank=True,
    )

    operating_system = models.CharField(
        max_length=255,
        blank=True,
    )

    success = models.BooleanField(
        default=False,
    )

    failure_reason = models.CharField(
        max_length=255,
        blank=True,
    )

    attempt_time = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-attempt_time"]
        verbose_name = "Login Attempt"
        verbose_name_plural = "Login Attempts"

        indexes = [
        models.Index(fields=["username"]),
        models.Index(fields=["ip_address"]),
        models.Index(fields=["success"]),
        models.Index(fields=["attempt_time"]),
    ]

    def __str__(self):
        status = "Success" if self.success else "Failed"
        return f"{self.username} - {status}"

# ==========================================================
# Password History
# ==========================================================

class PasswordHistory(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="password_history",
    )

    password = models.CharField(
        max_length=255,
    )

    changed_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-changed_at"]
        verbose_name = "Password History"
        verbose_name_plural = "Password Histories"

    def __str__(self):
        return f"{self.user.username} ({self.changed_at.date()})"
    
# ==========================================================
# Notification
# ==========================================================

class Notification(models.Model):

    PRIORITY_CHOICES = (
        ("LOW", "Low"),
        ("MEDIUM", "Medium"),
        ("HIGH", "High"),
        ("URGENT", "Urgent"),
    )

    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notifications",
    )

    title = models.CharField(
        max_length=255,
    )

    message = models.TextField()

    priority = models.CharField(
        max_length=10,
        choices=PRIORITY_CHOICES,
        default="MEDIUM",
    )

    is_read = models.BooleanField(
        default=False,
    )

    read_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"

        indexes = [
        models.Index(fields=["recipient"]),
        models.Index(fields=["is_read"]),
        models.Index(fields=["created_at"]),
    ]

    def __str__(self):
        return self.title
    def mark_as_read(self):

        if not self.is_read:

            self.is_read = True

            self.read_at = timezone.now()

            self.save(
                update_fields=[
                    "is_read",
                    "read_at",
                ]
            )

    def mark_as_unread(self):

        self.is_read = False

        self.read_at = None

        self.save(
            update_fields=[
                "is_read",
                "read_at",
            ]
        )

# ==========================================================
# System Setting
# ==========================================================

class SystemSetting(models.Model):

    school_name = models.CharField(
        max_length=255,
    )

    school_code = models.CharField(
        max_length=50,
        unique=True,
    )

    school_logo = models.ImageField(
        upload_to="system/logo/",
        null=True,
        blank=True,
    )

    email = models.EmailField(
        blank=True,
    )

    phone = models.CharField(
        max_length=30,
        blank=True,
    )

    website = models.URLField(
        blank=True,
    )

    address = models.TextField(
        blank=True,
    )

    city = models.CharField(
        max_length=100,
        blank=True,
    )

    country = models.CharField(
        max_length=100,
        blank=True,
    )

    currency = models.CharField(
        max_length=20,
        default="USD",
    )

    timezone = models.CharField(
        max_length=100,
        default="Africa/Juba",
    )

    academic_year = models.CharField(
        max_length=50,
        blank=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = "System Setting"
        verbose_name_plural = "System Settings"

    def __str__(self):
        return self.school_name
    
    def save(self, *args, **kwargs):

        if self.is_active:

            SystemSetting.objects.exclude(
                pk=self.pk
            ).update(
                is_active=False
            )

        super().save(*args, **kwargs)

    def clean(self):

        if self.currency:
            self.currency = self.currency.upper()

        super().clean()


# ==========================================================
# Email Template
# ==========================================================

class EmailTemplate(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    subject = models.CharField(
        max_length=255,
    )

    body = models.TextField()

    description = models.TextField(
        blank=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Email Template"
        verbose_name_plural = "Email Templates"

    def __str__(self):
        return self.name


# ==========================================================
# SMS Provider
# ==========================================================

class SMSProvider(models.Model):

    PROVIDER_CHOICES = (
        ("TWILIO", "Twilio"),
        ("AFRICASTALKING", "Africa's Talking"),
        ("INFOBIP", "Infobip"),
        ("CUSTOM", "Custom"),
    )

    provider = models.CharField(
        max_length=30,
        choices=PROVIDER_CHOICES,
    )

    api_key = models.CharField(
        max_length=255,
    )

    api_secret = models.CharField(
        max_length=255,
        blank=True,
    )

    sender_id = models.CharField(
        max_length=100,
        blank=True,
    )

    base_url = models.URLField(
        blank=True,
    )

    is_default = models.BooleanField(
        default=False,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["provider"]
        verbose_name = "SMS Provider"
        verbose_name_plural = "SMS Providers"

    def __str__(self):
        return self.provider


# ==========================================================
# File Attachment
# ==========================================================

class FileAttachment(models.Model):

    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="uploaded_files",
    )

    file = models.FileField(
        upload_to="attachments/",
    )

    file_name = models.CharField(
        max_length=255,
    )

    file_type = models.CharField(
        max_length=100,
        blank=True,
    )

    file_size = models.PositiveBigIntegerField()

    description = models.TextField(
        blank=True,
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-uploaded_at"]
        verbose_name = "File Attachment"
        verbose_name_plural = "File Attachments"

    def __str__(self):
        return self.file_name


# ==========================================================
# Activity Log
# ==========================================================

class ActivityLog(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="activities",
    )

    module = models.CharField(
        max_length=100,
    )

    action = models.CharField(
        max_length=100,
    )

    description = models.TextField()

    object_type = models.CharField(
        max_length=100,
        blank=True,
    )

    object_id = models.CharField(
        max_length=100,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Activity Log"
        verbose_name_plural = "Activity Logs"

    def __str__(self):
        username = self.user.username if self.user else "System"
        return f"{username} - {self.action}"

# ==========================================================
# API Key
# ==========================================================

class APIKey(models.Model):

    SERVICE_CHOICES = (
        ("PAYMENT", "Payment Gateway"),
        ("SMS", "SMS Gateway"),
        ("EMAIL", "Email Service"),
        ("STORAGE", "Cloud Storage"),
        ("THIRD_PARTY", "Third Party"),
    )

    name = models.CharField(
        max_length=100,
    )

    service = models.CharField(
        max_length=30,
        choices=SERVICE_CHOICES,
    )

    api_key = models.CharField(
        max_length=255,
    )

    api_secret = models.CharField(
        max_length=255,
        blank=True,
    )

    endpoint = models.URLField(
        blank=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "API Key"
        verbose_name_plural = "API Keys"

    def __str__(self):
        return self.name

    def masked_key(self):

        if len(self.api_key) <= 8:
            return "********"

        return (
            self.api_key[:4]
            + "********"
            + self.api_key[-4:]
        )
    
# ==========================================================
# Backup History
# ==========================================================

class BackupHistory(models.Model):

    BACKUP_TYPE = (
        ("DATABASE", "Database"),
        ("MEDIA", "Media Files"),
        ("FULL", "Full System"),
    )

    backup_type = models.CharField(
        max_length=20,
        choices=BACKUP_TYPE,
    )

    file_name = models.CharField(
        max_length=255,
    )

    file_path = models.CharField(
        max_length=500,
    )

    file_size = models.PositiveBigIntegerField()

    status = models.CharField(
        max_length=20,
        default="SUCCESS",
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Backup History"
        verbose_name_plural = "Backup Histories"

    def __str__(self):
        return self.file_name

# ==========================================================
# System Announcement
# ==========================================================

class SystemAnnouncement(models.Model):

    title = models.CharField(
        max_length=255,
    )

    message = models.TextField()

    start_date = models.DateTimeField()

    end_date = models.DateTimeField()

    is_active = models.BooleanField(
        default=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="announcements",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["-start_date"]
        verbose_name = "System Announcement"
        verbose_name_plural = "System Announcements"

    def __str__(self):
        return self.title


# ==========================================================
# User Preference
# ==========================================================

class UserPreference(models.Model):

    THEME_CHOICES = (
        ("LIGHT", "Light"),
        ("DARK", "Dark"),
        ("SYSTEM", "System"),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="preferences",
    )

    language = models.CharField(
        max_length=20,
        default="en",
    )

    theme = models.CharField(
        max_length=20,
        choices=THEME_CHOICES,
        default="SYSTEM",
    )

    timezone = models.CharField(
        max_length=100,
        default="Africa/Juba",
    )

    email_notifications = models.BooleanField(
        default=True,
    )

    sms_notifications = models.BooleanField(
        default=False,
    )

    push_notifications = models.BooleanField(
        default=True,
    )

    dashboard_layout = models.JSONField(
        default=dict,
        blank=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        verbose_name = "User Preference"
        verbose_name_plural = "User Preferences"

    def __str__(self):
        return f"{self.user.username} Preferences"