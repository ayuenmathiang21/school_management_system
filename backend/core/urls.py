from django.urls import include, path

from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    # =====================================================
    # Authentication
    # =====================================================
    LoginView,
    LogoutView,

    # =====================================================
    # Dashboard
    # =====================================================
    DashboardAPIView,
    DashboardSummaryAPIView,
    RecentActivityAPIView,
    SystemHealthAPIView,
    DashboardOverviewAPIView,

    PasswordResetRequestAPIView,
    PasswordResetConfirmAPIView,

    # =====================================================
    # System Administration
    # =====================================================
    SystemAdministrationAPIView,
    MaintenanceModeAPIView,
    DatabaseBackupAPIView,
    DatabaseRestoreAPIView,

    # =====================================================
    # System Configuration
    # =====================================================
    SchoolInformationAPIView,
    EmailConfigurationAPIView,
    SMSConfigurationAPIView,
    SecurityConfigurationAPIView,
    BackupConfigurationAPIView,

    # =====================================================
    # Reports
    # =====================================================
    SystemAnalyticsAPIView,
    UserActivityReportAPIView,
    LoginReportAPIView,
    SessionReportAPIView,
    NotificationReportAPIView,
    RoleDistributionAPIView,

    # =====================================================
    # Charts
    # =====================================================
    DailyLoginChartAPIView,
    NotificationChartAPIView,
    AuditActionChartAPIView,

    # =====================================================
    # User Profile and Utilities - Part 10
    # =====================================================
    UserProfileAPIView,
    ChangePasswordAPIView,
    UserPreferenceAPIView,

    # =====================================================
    # Export APIs - Part 10
    # =====================================================
    ExportUsersAPIView,
    ExportAuditLogsAPIView,

    # =====================================================
    # System Utilities - Part 10
    # =====================================================
    SystemDiagnosticsAPIView,
    SystemResetAPIView,

    # =====================================================
    # ViewSets
    # =====================================================
    UserViewSet,
    RoleViewSet,
    PermissionViewSet,
    UserRoleViewSet,
    RolePermissionViewSet,
    NotificationViewSet,
    AuditLogViewSet,
    LoginAttemptViewSet,
    UserSessionViewSet,
    SystemSettingViewSet,
)


# ==========================================================
# REST FRAMEWORK ROUTER
# ==========================================================

router = DefaultRouter()


router.register(
    r"users",
    UserViewSet,
    basename="users",
)

router.register(
    r"roles",
    RoleViewSet,
    basename="roles",
)

router.register(
    r"permissions",
    PermissionViewSet,
    basename="permissions",
)

router.register(
    r"user-roles",
    UserRoleViewSet,
    basename="user-roles",
)

router.register(
    r"role-permissions",
    RolePermissionViewSet,
    basename="role-permissions",
)

router.register(
    r"notifications",
    NotificationViewSet,
    basename="notifications",
)

router.register(
    r"audit-logs",
    AuditLogViewSet,
    basename="audit-logs",
)

router.register(
    r"login-attempts",
    LoginAttemptViewSet,
    basename="login-attempts",
)

router.register(
    r"user-sessions",
    UserSessionViewSet,
    basename="user-sessions",
)

router.register(
    r"system-settings",
    SystemSettingViewSet,
    basename="system-settings",
)


# ==========================================================
# URL PATTERNS
# ==========================================================

urlpatterns = [

    # ======================================================
    # Authentication
    # ======================================================

    path(
        "login/",
        LoginView.as_view(),
        name="login",
    ),

    path(
        "logout/",
        LogoutView.as_view(),
        name="logout",
    ),
        # ======================================================
    # Password Reset
    # ======================================================

    path(
        "password-reset/request/",
        PasswordResetRequestAPIView.as_view(),
        name="password-reset-request",
    ),

    path(
        "password-reset/confirm/",
        PasswordResetConfirmAPIView.as_view(),
        name="password-reset-confirm",
    ),

    path(
        "token/refresh/",
        TokenRefreshView.as_view(),
        name="token-refresh",
    ),

    # ======================================================
    # Dashboard
    # ======================================================

    path(
        "dashboard/",
        DashboardAPIView.as_view(),
        name="dashboard",
    ),

    path(
    "dashboard/overview/",
    DashboardOverviewAPIView.as_view(),
    name="dashboard-overview",
    ),

    path(
        "dashboard/summary/",
        DashboardSummaryAPIView.as_view(),
        name="dashboard-summary",
    ),

    path(
        "dashboard/recent-activity/",
        RecentActivityAPIView.as_view(),
        name="recent-activity",
    ),

    path(
        "system-health/",
        SystemHealthAPIView.as_view(),
        name="system-health",
    ),

    # ======================================================
    # System Administration
    # ======================================================

    path(
        "system-admin/",
        SystemAdministrationAPIView.as_view(),
        name="system-admin",
    ),

    path(
        "maintenance/",
        MaintenanceModeAPIView.as_view(),
        name="maintenance",
    ),

    path(
        "database/backup/",
        DatabaseBackupAPIView.as_view(),
        name="database-backup",
    ),

    path(
        "database/restore/",
        DatabaseRestoreAPIView.as_view(),
        name="database-restore",
    ),

    # ======================================================
    # System Configuration
    # ======================================================

    path(
        "school-information/",
        SchoolInformationAPIView.as_view(),
        name="school-information",
    ),

    path(
        "email-configuration/",
        EmailConfigurationAPIView.as_view(),
        name="email-configuration",
    ),

    path(
        "sms-configuration/",
        SMSConfigurationAPIView.as_view(),
        name="sms-configuration",
    ),

    path(
        "security-configuration/",
        SecurityConfigurationAPIView.as_view(),
        name="security-configuration",
    ),

    path(
        "backup-configuration/",
        BackupConfigurationAPIView.as_view(),
        name="backup-configuration",
    ),

    # ======================================================
    # Reports
    # ======================================================

    path(
        "reports/system-analytics/",
        SystemAnalyticsAPIView.as_view(),
        name="system-analytics",
    ),

    path(
        "reports/user-activity/",
        UserActivityReportAPIView.as_view(),
        name="user-activity",
    ),

    path(
        "reports/login-report/",
        LoginReportAPIView.as_view(),
        name="login-report",
    ),

    path(
        "reports/session-report/",
        SessionReportAPIView.as_view(),
        name="session-report",
    ),

    path(
        "reports/notification-report/",
        NotificationReportAPIView.as_view(),
        name="notification-report",
    ),

    path(
        "reports/role-distribution/",
        RoleDistributionAPIView.as_view(),
        name="role-distribution",
    ),

    # ======================================================
    # Charts
    # ======================================================

    path(
        "charts/daily-logins/",
        DailyLoginChartAPIView.as_view(),
        name="daily-logins",
    ),

    path(
        "charts/notifications/",
        NotificationChartAPIView.as_view(),
        name="notification-chart",
    ),

    path(
        "charts/audit-actions/",
        AuditActionChartAPIView.as_view(),
        name="audit-action-chart",
    ),

    # ======================================================
    # User Profile - Part 10
    # ======================================================

    path(
        "profile/",
        UserProfileAPIView.as_view(),
        name="profile",
    ),

    path(
        "change-password/",
        ChangePasswordAPIView.as_view(),
        name="change-password",
    ),

    path(
        "preferences/",
        UserPreferenceAPIView.as_view(),
        name="preferences",
    ),

    # ======================================================
    # Export APIs - Part 10
    # ======================================================

    path(
        "exports/users/",
        ExportUsersAPIView.as_view(),
        name="export-users",
    ),

    path(
        "exports/audit-logs/",
        ExportAuditLogsAPIView.as_view(),
        name="export-audit-logs",
    ),

    # ======================================================
    # System Utilities - Part 10
    # ======================================================

    path(
        "system-diagnostics/",
        SystemDiagnosticsAPIView.as_view(),
        name="system-diagnostics",
    ),

    path(
        "system-reset/",
        SystemResetAPIView.as_view(),
        name="system-reset",
    ),

    # ======================================================
    # REST Framework Router
    # ======================================================

    path(
        "",
        include(router.urls),
    ),
]