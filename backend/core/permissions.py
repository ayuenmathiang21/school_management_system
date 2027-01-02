
from rest_framework.permissions import BasePermission, SAFE_METHODS

from .models import Permission


# ==========================================================
# Helper Functions
# ==========================================================

def is_authenticated_active(user):
    return (
        user
        and user.is_authenticated
        and user.is_active
    )


def has_role(user, role_code):
    if not is_authenticated_active(user):
        return False

    if user.is_superuser:
        return True

    return user.assigned_roles.filter(
        role__code=role_code,
        role__is_active=True,
        is_active=True,
    ).exists()


def has_any_role(user, role_codes):
    if not is_authenticated_active(user):
        return False

    if user.is_superuser:
        return True

    return user.assigned_roles.filter(
        role__code__in=role_codes,
        role__is_active=True,
        is_active=True,
    ).exists()


def user_has_permission(user, permission_code):
    if not is_authenticated_active(user):
        return False

    if user.is_superuser:
        return True

    return Permission.objects.filter(
        code=permission_code,
        is_active=True,
        permission_roles__role__users__user=user,
        permission_roles__role__users__is_active=True,
        permission_roles__role__is_active=True,
    ).exists()


# ==========================================================
# Base RBAC Permission
# ==========================================================

class HasPermission(BasePermission):
    """
    Checks whether an authenticated user has a specific
    permission through an active role.
    """

    permission_code = None

    def has_permission(self, request, view):

        if not is_authenticated_active(request.user):
            return False

        if request.user.is_superuser:
            return True

        if not self.permission_code:
            return False

        return user_has_permission(
            request.user,
            self.permission_code,
        )


# ==========================================================
# Generic Authentication
# ==========================================================

class IsAuthenticatedUser(BasePermission):

    def has_permission(self, request, view):
        return is_authenticated_active(request.user)


# ==========================================================
# Role Permission Base
# ==========================================================

class RoleRequired(BasePermission):
    """
    Base class for checking a user's assigned role.
    """

    role_code = None

    def has_permission(self, request, view):

        if not self.role_code:
            return False

        return has_role(
            request.user,
            self.role_code,
        )


# ==========================================================
# Administrative Roles
# ==========================================================

class IsAdministrator(RoleRequired):
    role_code = "ADMIN"


class IsPrincipal(RoleRequired):
    role_code = "PRINCIPAL"


class IsVicePrincipal(RoleRequired):
    role_code = "VICE_PRINCIPAL"


# ==========================================================
# Academic Roles
# ==========================================================

class IsTeacher(RoleRequired):
    role_code = "TEACHER"


class IsClassTeacher(RoleRequired):
    role_code = "CLASS_TEACHER"


class IsExaminationOfficer(RoleRequired):
    role_code = "EXAMINATION_OFFICER"


class IsRegistrar(RoleRequired):
    role_code = "REGISTRAR"


class IsHeadOfDepartment(RoleRequired):
    role_code = "HEAD_OF_DEPARTMENT"


# ==========================================================
# Finance Roles
# ==========================================================

class IsAccountant(RoleRequired):
    role_code = "ACCOUNTANT"


class IsBursar(RoleRequired):
    role_code = "BURSAR"


# ==========================================================
# Student Services
# ==========================================================

class IsStudent(RoleRequired):
    role_code = "STUDENT"


class IsParent(RoleRequired):
    role_code = "PARENT"


class IsReceptionist(RoleRequired):
    role_code = "RECEPTIONIST"


class IsSchoolNurse(RoleRequired):
    role_code = "SCHOOL_NURSE"


class IsGuidanceCounselor(RoleRequired):
    role_code = "GUIDANCE_COUNSELOR"


# ==========================================================
# Operational Roles
# ==========================================================

class IsLibrarian(RoleRequired):
    role_code = "LIBRARIAN"


class IsICTOfficer(RoleRequired):
    role_code = "ICT_OFFICER"


class IsHostelMaster(RoleRequired):
    role_code = "HOSTEL_MASTER"


class IsHostelWarden(RoleRequired):
    role_code = "HOSTEL_WARDEN"


class IsTransportOfficer(RoleRequired):
    role_code = "TRANSPORT_OFFICER"


class IsStoreKeeper(RoleRequired):
    role_code = "STORE_KEEPER"


class IsHumanResourceOfficer(RoleRequired):
    role_code = "HR_OFFICER"


class IsDisciplineMaster(RoleRequired):
    role_code = "DISCIPLINE_MASTER"


# ==========================================================
# Read-Only Permission
# ==========================================================

class ReadOnly(BasePermission):
    """
    Allows GET, HEAD and OPTIONS requests.
    """

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS


# ==========================================================
# Owner Or Read Only
# ==========================================================

class IsOwnerOrReadOnly(BasePermission):

    def has_permission(self, request, view):
        return is_authenticated_active(request.user)

    def has_object_permission(self, request, view, obj):

        if request.method in SAFE_METHODS:
            return True

        user = request.user

        if user.is_superuser:
            return True

        if hasattr(obj, "user"):
            return obj.user == user

        if hasattr(obj, "owner"):
            return obj.owner == user

        if hasattr(obj, "created_by"):
            return obj.created_by == user

        return False


# ==========================================================
# Self Or Administrator
# ==========================================================

class IsSelfOrAdmin(BasePermission):

    def has_permission(self, request, view):
        return is_authenticated_active(request.user)

    def has_object_permission(self, request, view, obj):

        user = request.user

        if not is_authenticated_active(user):
            return False

        if user.is_superuser:
            return True

        if has_role(user, "ADMIN"):
            return True

        return obj == user


# ==========================================================
# Administrator Or Read Only
# ==========================================================

class AdminOrReadOnly(BasePermission):

    def has_permission(self, request, view):

        if request.method in SAFE_METHODS:
            return True

        return has_role(request.user, "ADMIN")


# ==========================================================
# Teacher Or Read Only
# ==========================================================

class TeacherOrReadOnly(BasePermission):

    def has_permission(self, request, view):

        if request.method in SAFE_METHODS:
            return True

        return has_any_role(
            request.user,
            [
                "ADMIN",
                "PRINCIPAL",
                "VICE_PRINCIPAL",
                "TEACHER",
            ],
        )


# ==========================================================
# Staff Only
# ==========================================================

class StaffOnly(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        return (
            is_authenticated_active(user)
            and user.is_staff
        )


# ==========================================================
# Active User Required
# ==========================================================

class ActiveUserRequired(BasePermission):

    def has_permission(self, request, view):
        return is_authenticated_active(request.user)


# ==========================================================
# Unlocked User Required
# ==========================================================

class UnlockedUserRequired(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        return (
            is_authenticated_active(user)
            and not user.is_locked
        )


# ==========================================================
# Superuser Only
# ==========================================================

class IsSuperUser(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        return (
            is_authenticated_active(user)
            and user.is_superuser
        )


# ==========================================================
# Active Staff Required
# ==========================================================

class ActiveStaffRequired(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        return (
            is_authenticated_active(user)
            and user.is_staff
        )


# ==========================================================
# Has Any Role
# ==========================================================

class HasAnyRole(BasePermission):

    def has_permission(self, request, view):

        roles = getattr(view, "required_roles", [])

        if not roles:
            return False

        return has_any_role(
            request.user,
            roles,
        )


# ==========================================================
# Has All Roles
# ==========================================================

class HasAllRoles(BasePermission):

    def has_permission(self, request, view):

        user = request.user
        roles = set(getattr(view, "required_roles", []))

        if not roles or not is_authenticated_active(user):
            return False

        if user.is_superuser:
            return True

        assigned_roles = set(
            user.assigned_roles.filter(
                is_active=True,
                role__is_active=True,
            ).values_list(
                "role__code",
                flat=True,
            )
        )

        return roles.issubset(assigned_roles)


# ==========================================================
# Has Any Permission
# ==========================================================

class HasAnyPermission(BasePermission):

    def has_permission(self, request, view):

        user = request.user
        permissions = getattr(view, "required_permissions", [])

        if not permissions or not is_authenticated_active(user):
            return False

        if user.is_superuser:
            return True

        return Permission.objects.filter(
            code__in=permissions,
            is_active=True,
            permission_roles__role__users__user=user,
            permission_roles__role__users__is_active=True,
            permission_roles__role__is_active=True,
        ).exists()


# ==========================================================
# Has All Permissions
# ==========================================================

class HasAllPermissions(BasePermission):

    def has_permission(self, request, view):

        user = request.user
        permissions = set(
            getattr(view, "required_permissions", [])
        )

        if not permissions or not is_authenticated_active(user):
            return False

        if user.is_superuser:
            return True

        assigned_permissions = set(
            Permission.objects.filter(
                is_active=True,
                permission_roles__role__users__user=user,
                permission_roles__role__users__is_active=True,
                permission_roles__role__is_active=True,
            ).values_list(
                "code",
                flat=True,
            ).distinct()
        )

        return permissions.issubset(assigned_permissions)


# ==========================================================
# Module Permission Base
# ==========================================================

class ModulePermission(HasPermission):
    """
    Checks a specific module permission code.
    """

    permission_code = None


# ==========================================================
# Module Permissions
# ==========================================================

class CanManageUsers(ModulePermission):
    permission_code = "MANAGE_USERS"


class CanManageStudents(ModulePermission):
    permission_code = "MANAGE_STUDENTS"


class CanManageTeachers(ModulePermission):
    permission_code = "MANAGE_TEACHERS"


class CanManageAcademics(ModulePermission):
    permission_code = "MANAGE_ACADEMICS"


class CanManageExaminations(ModulePermission):
    permission_code = "MANAGE_EXAMINATIONS"


class CanManageAttendance(ModulePermission):
    permission_code = "MANAGE_ATTENDANCE"


class CanManageFees(ModulePermission):
    permission_code = "MANAGE_FEES"


class CanManageLibrary(ModulePermission):
    permission_code = "MANAGE_LIBRARY"


class CanManageHostel(ModulePermission):
    permission_code = "MANAGE_HOSTEL"


class CanManageTransport(ModulePermission):
    permission_code = "MANAGE_TRANSPORT"


class CanManageHR(ModulePermission):
    permission_code = "MANAGE_HR"


class CanManagePayroll(ModulePermission):
    permission_code = "MANAGE_PAYROLL"


class CanManageInventory(ModulePermission):
    permission_code = "MANAGE_INVENTORY"


class CanManageTimetable(ModulePermission):
    permission_code = "MANAGE_TIMETABLE"


class CanManageSystem(ModulePermission):
    """
    System management is controlled through the custom RBAC
    permission system. Superusers are allowed by HasPermission.
    """

    permission_code = "MANAGE_SYSTEM"


class CanViewReports(ModulePermission):
    permission_code = "VIEW_REPORTS"


# ==========================================================
# Module Exports
# ==========================================================

__all__ = [
    "HasPermission",
    "IsAuthenticatedUser",

    "IsAdministrator",
    "IsPrincipal",
    "IsVicePrincipal",

    "IsTeacher",
    "IsClassTeacher",
    "IsExaminationOfficer",
    "IsRegistrar",
    "IsHeadOfDepartment",

    "IsAccountant",
    "IsBursar",

    "IsStudent",
    "IsParent",
    "IsReceptionist",
    "IsSchoolNurse",
    "IsGuidanceCounselor",

    "IsICTOfficer",
    "IsLibrarian",
    "IsTransportOfficer",
    "IsHostelMaster",
    "IsHostelWarden",
    "IsStoreKeeper",
    "IsDisciplineMaster",
    "IsHumanResourceOfficer",

    "ReadOnly",
    "IsOwnerOrReadOnly",
    "IsSelfOrAdmin",
    "AdminOrReadOnly",
    "TeacherOrReadOnly",
    "StaffOnly",
    "ActiveUserRequired",
    "UnlockedUserRequired",
    "IsSuperUser",
    "ActiveStaffRequired",

    "RoleRequired",
    "HasAnyRole",
    "HasAllRoles",
    "HasAnyPermission",
    "HasAllPermissions",

    "CanManageUsers",
    "CanManageStudents",
    "CanManageTeachers",
    "CanManageAcademics",
    "CanManageExaminations",
    "CanManageAttendance",
    "CanManageFees",
    "CanManageLibrary",
    "CanManageHostel",
    "CanManageTransport",
    "CanManageHR",
    "CanManagePayroll",
    "CanManageInventory",
    "CanManageTimetable",
    "CanManageSystem",
    "CanViewReports",
]
