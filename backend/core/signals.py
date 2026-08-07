from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.utils import timezone

from .models import (
    User,
    UserPreference,
    PasswordHistory,
    UserSession,
    AuditLog,
)


# ==========================================================
# Automatically Create User Preference
# ==========================================================

@receiver(post_save, sender=User)
def create_user_preference(sender, instance, created, **kwargs):

    if created:

        UserPreference.objects.get_or_create(
            user=instance
        )


# ==========================================================
# Store Initial Password History
# ==========================================================

@receiver(post_save, sender=User)
def create_password_history(sender, instance, created, **kwargs):

    if created:

        PasswordHistory.objects.create(
            user=instance,
            password=instance.password,
        )


# ==========================================================
# Update Password History When Password Changes
# ==========================================================

@receiver(pre_save, sender=User)
def save_password_history(sender, instance, **kwargs):

    if not instance.pk:
        return

    try:

        previous = User.objects.get(pk=instance.pk)

    except User.DoesNotExist:
        return

    if previous.password != instance.password:

        PasswordHistory.objects.create(
            user=instance,
            password=previous.password,
        )


# ==========================================================
# Unlock User When Reactivated
# ==========================================================

@receiver(post_save, sender=User)
def unlock_reactivated_user(sender, instance, **kwargs):

    if instance.is_active and instance.is_locked:

        instance.is_locked = False
        instance.failed_login_attempts = 0

        User.objects.filter(
            pk=instance.pk
        ).update(
            is_locked=False,
            failed_login_attempts=0,
        )


# ==========================================================
# Close Active Sessions When User Is Deactivated
# ==========================================================

@receiver(post_save, sender=User)
def terminate_sessions_on_deactivation(sender, instance, **kwargs):

    if not instance.is_active:

        UserSession.objects.filter(
            user=instance,
            is_active=True,
        ).update(
            is_active=False,
            logout_time=timezone.now(),
            last_activity=timezone.now(),
        )


# ==========================================================
# Audit User Creation
# ==========================================================

@receiver(post_save, sender=User)
def audit_user_creation(sender, instance, created, **kwargs):

    if created:

        AuditLog.objects.create(
            user=instance,
            action="CREATE",
            module="Core",
            description=f"User '{instance.username}' created.",
            object_id=str(instance.pk),
        )