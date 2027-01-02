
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
# Track Previous User State
# ==========================================================

@receiver(pre_save, sender=User)
def track_user_previous_state(sender, instance, **kwargs):
    """
    Capture the previous account state before saving.

    This allows post_save signals to detect actual activation
    and deactivation transitions.
    """

    instance._previous_is_active = None

    if not instance.pk:
        return

    update_fields = kwargs.get("update_fields")

    try:
        previous = User.objects.only(
            "password",
            "is_active",
        ).get(pk=instance.pk)

    except User.DoesNotExist:
        return

    instance._previous_is_active = previous.is_active

    # Do not record a password change if password is not
    # included in this particular save operation.
    if update_fields is not None and "password" not in update_fields:
        return

    # Record the previous password hash only when it changes.
    if previous.password != instance.password:

        PasswordHistory.objects.create(
            user=instance,
            password=previous.password,
        )


# ==========================================================
# Automatically Create User Preference
# ==========================================================

@receiver(post_save, sender=User)
def create_user_preference(sender, instance, created, **kwargs):

    if created:
        UserPreference.objects.get_or_create(
            user=instance,
        )


# ==========================================================
# Store Initial Password History
# ==========================================================

@receiver(post_save, sender=User)
def create_initial_password_history(
    sender,
    instance,
    created,
    **kwargs,
):
    """
    Store the initial password hash when a user is created.

    Password changes after creation are handled by
    track_user_previous_state().
    """

    if created and instance.password:

        PasswordHistory.objects.get_or_create(
            user=instance,
            password=instance.password,
        )


# ==========================================================
# Unlock User When Reactivated
# ==========================================================

@receiver(post_save, sender=User)
def unlock_reactivated_user(sender, instance, **kwargs):
    """
    Unlock an account only when it changes from inactive
    to active.

    Saving an already active, locked account must not
    automatically unlock it.
    """

    was_active = getattr(
        instance,
        "_previous_is_active",
        None,
    )

    if was_active is False and instance.is_active:

        instance.is_locked = False
        instance.failed_login_attempts = 0

        User.objects.filter(
            pk=instance.pk,
        ).update(
            is_locked=False,
            failed_login_attempts=0,
        )


# ==========================================================
# Close Active Sessions When User Is Deactivated
# ==========================================================

@receiver(post_save, sender=User)
def terminate_sessions_on_deactivation(
    sender,
    instance,
    **kwargs,
):
    """
    Terminate active sessions when an account changes
    from active to inactive.
    """

    was_active = getattr(
        instance,
        "_previous_is_active",
        None,
    )

    if was_active is True and not instance.is_active:

        now = timezone.now()

        UserSession.objects.filter(
            user=instance,
            is_active=True,
        ).update(
            is_active=False,
            logout_time=now,
            last_activity=now,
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
