from django.contrib.auth import authenticate
from django.contrib.auth.models import update_last_login
from django.utils import timezone

from rest_framework import exceptions

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    User,
    UserSession,
    LoginAttempt,
    AuditLog,
)


# ==========================================================
# Custom JWT Authentication
# ==========================================================

class CustomJWTAuthentication(JWTAuthentication):
    """
    JWT Authentication with additional account validation.
    """

    def get_user(self, validated_token):

        user = super().get_user(validated_token)

        if not user.is_active:

            raise exceptions.AuthenticationFailed(
                "User account is inactive."
            )

        if getattr(user, "is_locked", False):

            raise exceptions.AuthenticationFailed(
                "Your account has been locked."
            )

        return user


# ==========================================================
# Login Service
# ==========================================================

class AuthenticationService:

    @staticmethod
    def login(request, username, password):

        user = authenticate(
            request=request,
            username=username,
            password=password,
        )

        if user is None:

            LoginAttempt.objects.create(
                username=username,
                ip_address=AuthenticationService.get_client_ip(request),
                success=False,
                attempted_at=timezone.now(),
            )

            raise exceptions.AuthenticationFailed(
                "Invalid username or password."
            )

        if not user.is_active:

            raise exceptions.AuthenticationFailed(
                "Account is inactive."
            )

        if getattr(user, "is_locked", False):

            raise exceptions.AuthenticationFailed(
                "Account has been locked."
            )

        refresh = RefreshToken.for_user(user)

        update_last_login(None, user)

        return {
            "user": user,
            "refresh": str(refresh),
            "access": str(refresh.access_token),
        }

import platform

from django.utils import timezone

from rest_framework import exceptions

from .models import (
    UserSession,
    LoginAttempt,
    AuditLog,
)


class AuthenticationService:

    @staticmethod
    def create_session(request, user):

        return UserSession.objects.create(

            user=user,

            session_key=request.session.session_key,

            ip_address=AuthenticationService.get_client_ip(request),

            user_agent=request.META.get(
                "HTTP_USER_AGENT",
                ""
            ),

            device=AuthenticationService.get_device_name(request),

            login_time=timezone.now(),

            expires_at=timezone.now()
            + timezone.timedelta(days=1),

            is_active=True,
        )

    @staticmethod
    def log_successful_login(request, user):

        LoginAttempt.objects.create(

            user=user,

            username=user.username,

            ip_address=AuthenticationService.get_client_ip(request),

            success=True,

            attempted_at=timezone.now(),
        )

    @staticmethod
    def create_audit_log(request, user):

        AuditLog.objects.create(

            user=user,

            action="LOGIN",

            model_name="User",

            object_id=str(user.pk),

            description="User logged into the system.",

            ip_address=AuthenticationService.get_client_ip(request),

            user_agent=request.META.get(
                "HTTP_USER_AGENT",
                ""
            ),
        )

    @staticmethod
    def logout(request):

        if request.user.is_authenticated:

            UserSession.objects.filter(

                user=request.user,

                session_key=request.session.session_key,

                is_active=True,

            ).update(

                logout_time=timezone.now(),

                is_active=False,

            )

            AuditLog.objects.create(

                user=request.user,

                action="LOGOUT",

                model_name="User",

                object_id=str(request.user.pk),

                description="User logged out.",

                ip_address=AuthenticationService.get_client_ip(request),

                user_agent=request.META.get(
                    "HTTP_USER_AGENT",
                    ""
                ),
            )

    @staticmethod
    def get_client_ip(request):

        forwarded = request.META.get(
            "HTTP_X_FORWARDED_FOR"
        )

        if forwarded:

            return forwarded.split(",")[0].strip()

        return request.META.get(
            "REMOTE_ADDR",
            ""
        )

    @staticmethod
    def get_device_name(request):

        user_agent = request.META.get(
            "HTTP_USER_AGENT",
            ""
        ).lower()

        if "windows" in user_agent:
            return "Windows"

        if "android" in user_agent:
            return "Android"

        if "iphone" in user_agent:
            return "iPhone"

        if "ipad" in user_agent:
            return "iPad"

        if "macintosh" in user_agent:
            return "macOS"

        if "linux" in user_agent:
            return "Linux"

        return platform.system()


from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from rest_framework import exceptions

from .models import (
    User,
    LoginAttempt,
    PasswordHistory,
)


class AuthenticationService:

    MAX_LOGIN_ATTEMPTS = getattr(
        settings,
        "MAX_LOGIN_ATTEMPTS",
        5,
    )

    ACCOUNT_LOCK_DURATION = getattr(
        settings,
        "ACCOUNT_LOCK_DURATION",
        30,  # minutes
    )

    PASSWORD_HISTORY_COUNT = getattr(
        settings,
        "PASSWORD_HISTORY_COUNT",
        5,
    )

    PASSWORD_EXPIRY_DAYS = getattr(
        settings,
        "PASSWORD_EXPIRY_DAYS",
        90,
    )

    # ======================================================
    # Failed Login
    # ======================================================

    @staticmethod
    def register_failed_login(user):

        if user is None:
            return

        user.failed_login_attempts += 1

        if (
            user.failed_login_attempts
            >= AuthenticationService.MAX_LOGIN_ATTEMPTS
        ):

            user.is_locked = True

            user.locked_at = timezone.now()

        user.save(
            update_fields=[
                "failed_login_attempts",
                "is_locked",
                "locked_at",
            ]
        )

    # ======================================================
    # Successful Login
    # ======================================================

    @staticmethod
    def register_successful_login(user):

        user.failed_login_attempts = 0

        user.is_locked = False

        user.locked_at = None

        user.last_login = timezone.now()

        user.save(
            update_fields=[
                "failed_login_attempts",
                "is_locked",
                "locked_at",
                "last_login",
            ]
        )

    # ======================================================
    # Unlock Account
    # ======================================================

    @staticmethod
    def unlock_account(user):

        user.is_locked = False

        user.failed_login_attempts = 0

        user.locked_at = None

        user.save(
            update_fields=[
                "is_locked",
                "failed_login_attempts",
                "locked_at",
            ]
        )

    # ======================================================
    # Auto Unlock
    # ======================================================

    @staticmethod
    def auto_unlock(user):

        if not user.is_locked:
            return

        if user.locked_at is None:
            return

        unlock_time = (
            user.locked_at
            + timedelta(
                minutes=AuthenticationService.ACCOUNT_LOCK_DURATION
            )
        )

        if timezone.now() >= unlock_time:

            AuthenticationService.unlock_account(
                user
            )

    # ======================================================
    # Password Expiration
    # ======================================================

    @staticmethod
    def password_expired(user):

        if not user.last_password_change:

            return True

        expiry = (
            user.last_password_change
            + timedelta(
                days=AuthenticationService.PASSWORD_EXPIRY_DAYS
            )
        )

        return timezone.now() >= expiry

    # ======================================================
    # Password History
    # ======================================================

    @staticmethod
    def validate_password_history(
        user,
        encoded_password,
    ):

        history = PasswordHistory.objects.filter(
            user=user
        ).order_by(
            "-created_at"
        )[
            :AuthenticationService.PASSWORD_HISTORY_COUNT
        ]

        for item in history:

            if item.password == encoded_password:

                raise exceptions.ValidationError(
                    "You cannot reuse one of your recent passwords."
                )

        return True

    # ======================================================
    # Account Status
    # ======================================================

    @staticmethod
    def validate_account(user):

        if not user.is_active:

            raise exceptions.AuthenticationFailed(
                "Your account has been deactivated."
            )

        AuthenticationService.auto_unlock(user)

        if user.is_locked:

            raise exceptions.AuthenticationFailed(
                "Your account is locked."
            )

        if AuthenticationService.password_expired(
            user
        ):

            raise exceptions.AuthenticationFailed(
                "Your password has expired."
            )

        return True


from uuid import uuid4

from django.utils import timezone
from django.core.signing import TimestampSigner

from rest_framework import exceptions

from rest_framework_simplejwt.tokens import (
    RefreshToken,
    AccessToken,
    TokenError,
)


class TokenService:
    """
    JWT Token Management Service
    """

    signer = TimestampSigner()

    # ======================================================
    # Generate JWT Tokens
    # ======================================================

    @staticmethod
    def generate_tokens(user):

        refresh = RefreshToken.for_user(user)

        refresh["username"] = user.username
        refresh["email"] = user.email
        refresh["user_id"] = user.pk

        access = refresh.access_token

        access["username"] = user.username
        access["email"] = user.email
        access["user_id"] = user.pk

        return {
            "refresh": str(refresh),
            "access": str(access),
        }

    # ======================================================
    # Refresh Access Token
    # ======================================================

    @staticmethod
    def refresh_access_token(refresh_token):

        try:

            refresh = RefreshToken(refresh_token)

            access = refresh.access_token

            return {
                "access": str(access),
            }

        except TokenError:

            raise exceptions.AuthenticationFailed(
                "Invalid refresh token."
            )

    # ======================================================
    # Verify Access Token
    # ======================================================

    @staticmethod
    def verify_access_token(token):

        try:

            AccessToken(token)

            return True

        except TokenError:

            raise exceptions.AuthenticationFailed(
                "Invalid or expired access token."
            )

    # ======================================================
    # Blacklist Refresh Token
    # ======================================================

    @staticmethod
    def blacklist(refresh_token):

        try:

            token = RefreshToken(refresh_token)

            token.blacklist()

            return True

        except TokenError:

            raise exceptions.AuthenticationFailed(
                "Unable to blacklist token."
            )

    # ======================================================
    # Logout From All Devices
    # ======================================================

    @staticmethod
    def logout_everywhere(user):

        UserSession.objects.filter(
            user=user,
            is_active=True,
        ).update(
            is_active=False,
            logout_time=timezone.now(),
        )

    # ======================================================
    # Password Reset Token
    # ======================================================

    @staticmethod
    def generate_password_reset_token(user):

        token = TokenService.signer.sign(
            f"{user.pk}:{uuid4()}"
        )

        return token

    # ======================================================
    # Verify Password Reset Token
    # ======================================================

    @staticmethod
    def verify_password_reset_token(
        token,
        max_age=3600,
    ):

        try:

            value = TokenService.signer.unsign(
                token,
                max_age=max_age,
            )

            user_id = value.split(":")[0]

            return User.objects.get(
                pk=user_id
            )

        except Exception:

            raise exceptions.AuthenticationFailed(
                "Invalid or expired password reset token."
            )

    # ======================================================
    # Email Verification Token
    # ======================================================

    @staticmethod
    def generate_email_verification_token(user):

        return TokenService.signer.sign(
            f"verify:{user.pk}:{uuid4()}"
        )

    # ======================================================
    # Verify Email Token
    # ======================================================

    @staticmethod
    def verify_email_token(
        token,
        max_age=86400,
    ):

        try:

            value = TokenService.signer.unsign(
                token,
                max_age=max_age,
            )

            _, user_id, _ = value.split(":")

            return User.objects.get(
                pk=user_id
            )

        except Exception:

            raise exceptions.AuthenticationFailed(
                "Email verification token is invalid or expired."
            )


import random

from django.core.cache import cache
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

from rest_framework import exceptions

from .models import AuditLog


class AuthenticationService:

    OTP_EXPIRY = 300  # 5 minutes

    # ======================================================
    # Generate One-Time Password (OTP)
    # ======================================================

    @staticmethod
    def generate_otp(user):

        otp = str(random.randint(100000, 999999))

        cache.set(
            f"otp_{user.pk}",
            otp,
            timeout=AuthenticationService.OTP_EXPIRY,
        )

        return otp

    # ======================================================
    # Verify OTP
    # ======================================================

    @staticmethod
    def verify_otp(user, otp):

        cached_otp = cache.get(
            f"otp_{user.pk}"
        )

        if cached_otp is None:

            raise exceptions.AuthenticationFailed(
                "OTP has expired."
            )

        if cached_otp != otp:

            raise exceptions.AuthenticationFailed(
                "Invalid OTP."
            )

        cache.delete(
            f"otp_{user.pk}"
        )

        return True

    # ======================================================
    # Send Login OTP
    # ======================================================

    @staticmethod
    def send_login_otp(user):

        otp = AuthenticationService.generate_otp(
            user
        )

        send_mail(

            subject="School Management System Login OTP",

            message=(
                f"Dear {user.get_full_name()},\n\n"
                f"Your login verification code is:\n\n"
                f"{otp}\n\n"
                f"This code expires in 5 minutes."
            ),

            from_email=settings.DEFAULT_FROM_EMAIL,

            recipient_list=[user.email],

            fail_silently=False,
        )

        return otp

    # ======================================================
    # Send Password Reset Email
    # ======================================================

    @staticmethod
    def send_password_reset_email(user):

        token = TokenService.generate_password_reset_token(
            user
        )

        reset_link = (
            f"{settings.FRONTEND_URL}"
            f"/reset-password/{token}"
        )

        send_mail(

            subject="Password Reset",

            message=(
                f"Hello {user.get_full_name()},\n\n"
                f"Click the link below to reset your password:\n\n"
                f"{reset_link}\n\n"
                f"This link expires in one hour."
            ),

            from_email=settings.DEFAULT_FROM_EMAIL,

            recipient_list=[user.email],

            fail_silently=False,
        )

        return token

    # ======================================================
    # Send Email Verification
    # ======================================================

    @staticmethod
    def send_email_verification(user):

        token = TokenService.generate_email_verification_token(
            user
        )

        verification_link = (
            f"{settings.FRONTEND_URL}"
            f"/verify-email/{token}"
        )

        send_mail(

            subject="Verify Your Email",

            message=(
                f"Hello {user.get_full_name()},\n\n"
                f"Please verify your email by clicking:\n\n"
                f"{verification_link}"
            ),

            from_email=settings.DEFAULT_FROM_EMAIL,

            recipient_list=[user.email],

            fail_silently=False,
        )

        return token

    # ======================================================
    # Mark Email As Verified
    # ======================================================

    @staticmethod
    def verify_email(user):

        user.email_verified = True

        user.email_verified_at = timezone.now()

        user.save(
            update_fields=[
                "email_verified",
                "email_verified_at",
            ]
        )

        AuditLog.objects.create(

            user=user,

            action="VERIFY_EMAIL",

            module="Authentication",

            description="Email address verified.",

            object_id=str(user.pk),
        )

        return True


from django.utils import timezone
from django.core.cache import cache

from rest_framework import exceptions

from rest_framework_simplejwt.token_blacklist.models import (
    OutstandingToken,
    BlacklistedToken,
)


class AuthenticationService:

    # ======================================================
    # Logout From Current Device
    # ======================================================

    @staticmethod
    def logout_current_device(request):

        if request.user.is_authenticated:

            UserSession.objects.filter(
                user=request.user,
                session_key=request.session.session_key,
                is_active=True,
            ).update(
                is_active=False,
                logout_time=timezone.now(),
            )

            request.session.flush()

    # ======================================================
    # Logout From All Devices
    # ======================================================

    @staticmethod
    def logout_all_devices(user):

        UserSession.objects.filter(
            user=user,
            is_active=True,
        ).update(
            is_active=False,
            logout_time=timezone.now(),
        )

        outstanding_tokens = OutstandingToken.objects.filter(
            user=user
        )

        for token in outstanding_tokens:

            BlacklistedToken.objects.get_or_create(
                token=token
            )

    # ======================================================
    # Remove Expired Sessions
    # ======================================================

    @staticmethod
    def cleanup_sessions(days=30):

        expiry_date = timezone.now() - timezone.timedelta(days=days)

        UserSession.objects.filter(
            logout_time__lt=expiry_date
        ).delete()

    # ======================================================
    # Remove Expired Login Attempts
    # ======================================================

    @staticmethod
    def cleanup_login_attempts(days=90):

        expiry_date = timezone.now() - timezone.timedelta(days=days)

        LoginAttempt.objects.filter(
            attempted_at__lt=expiry_date
        ).delete()

    # ======================================================
    # Clear OTP Cache
    # ======================================================

    @staticmethod
    def clear_otp(user):

        cache.delete(
            f"otp_{user.pk}"
        )

    # ======================================================
    # Active Session Count
    # ======================================================

    @staticmethod
    def active_sessions(user):

        return UserSession.objects.filter(
            user=user,
            is_active=True,
        ).count()

    # ======================================================
    # Failed Login Count
    # ======================================================

    @staticmethod
    def failed_attempts(user):

        return LoginAttempt.objects.filter(
            user=user,
            success=False,
        ).count()

    # ======================================================
    # Last Login Attempt
    # ======================================================

    @staticmethod
    def last_login_attempt(user):

        return LoginAttempt.objects.filter(
            user=user
        ).order_by(
            "-attempted_at"
        ).first()

    # ======================================================
    # Authentication Health
    # ======================================================

    @staticmethod
    def authentication_status(user):

        return {

            "authenticated": user.is_authenticated,

            "active": user.is_active,

            "locked": user.is_locked,

            "email_verified": getattr(
                user,
                "email_verified",
                False,
            ),

            "active_sessions":
                AuthenticationService.active_sessions(
                    user
                ),

            "failed_attempts":
                AuthenticationService.failed_attempts(
                    user
                ),

            "last_login":
                user.last_login,

            "password_expired":
                AuthenticationService.password_expired(
                    user
                ),
        }


# ======================================================
# Module Exports
# ======================================================

__all__ = [

    "CustomJWTAuthentication",

    "AuthenticationService",

    "TokenService",
]