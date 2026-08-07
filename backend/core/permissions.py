from rest_framework.permissions import BasePermission

from .models import Permission


# ==========================================================
# Base RBAC Permission
# ==========================================================

class HasPermission(BasePermission):
    """
    Base permission class that checks whether
    the authenticated user has a specific permission.
    """

    permission_code = None

    def has_permission(self, request, view):

        user = request.user

        if not user or not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        if self.permission_code is None:
            return False

        return Permission.objects.filter(
            code=self.permission_code,
            permission_roles__role__users__user=user,
            permission_roles__role__users__is_active=True,
            is_active=True,
        ).exists()


# ==========================================================
# Generic Authenticated Permission
# ==========================================================

class IsAuthenticatedUser(BasePermission):

    def has_permission(self, request, view):

        return (
            request.user
            and request.user.is_authenticated
            and request.user.is_active
        )


# ==========================================================
# Administrator Permission
# ==========================================================

class IsAdministrator(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        return user.user_roles.filter(
            role__code="ADMIN",
            is_active=True,
        ).exists()


# ==========================================================
# Principal Permission
# ==========================================================

class IsPrincipal(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="PRINCIPAL",
            is_active=True,
        ).exists()


# ==========================================================
# Vice Principal Permission
# ==========================================================

class IsVicePrincipal(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="VICE_PRINCIPAL",
            is_active=True,
        ).exists()

from rest_framework.permissions import BasePermission


# ==========================================================
# Teacher Permission
# ==========================================================

class IsTeacher(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="TEACHER",
            is_active=True,
        ).exists()


# ==========================================================
# Class Teacher Permission
# ==========================================================

class IsClassTeacher(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="CLASS_TEACHER",
            is_active=True,
        ).exists()


# ==========================================================
# Accountant Permission
# ==========================================================

class IsAccountant(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="ACCOUNTANT",
            is_active=True,
        ).exists()


# ==========================================================
# Registrar Permission
# ==========================================================

class IsRegistrar(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="REGISTRAR",
            is_active=True,
        ).exists()


# ==========================================================
# Librarian Permission
# ==========================================================

class IsLibrarian(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="LIBRARIAN",
            is_active=True,
        ).exists()


# ==========================================================
# Examination Officer Permission
# ==========================================================

class IsExaminationOfficer(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="EXAMINATION_OFFICER",
            is_active=True,
        ).exists()


# ==========================================================
# Student Permission
# ==========================================================

class IsStudent(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="STUDENT",
            is_active=True,
        ).exists()


# ==========================================================
# Parent Permission
# ==========================================================

class IsParent(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="PARENT",
            is_active=True,
        ).exists()


from rest_framework.permissions import BasePermission


# ==========================================================
# Receptionist Permission
# ==========================================================

class IsReceptionist(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="RECEPTIONIST",
            is_active=True,
        ).exists()


# ==========================================================
# Bursar Permission
# ==========================================================

class IsBursar(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="BURSAR",
            is_active=True,
        ).exists()


# ==========================================================
# Head of Department Permission
# ==========================================================

class IsHeadOfDepartment(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="HEAD_OF_DEPARTMENT",
            is_active=True,
        ).exists()


# ==========================================================
# Discipline Master Permission
# ==========================================================

class IsDisciplineMaster(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="DISCIPLINE_MASTER",
            is_active=True,
        ).exists()


# ==========================================================
# School Nurse Permission
# ==========================================================

class IsSchoolNurse(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="SCHOOL_NURSE",
            is_active=True,
        ).exists()


# ==========================================================
# ICT Officer Permission
# ==========================================================

class IsICTOfficer(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="ICT_OFFICER",
            is_active=True,
        ).exists()


# ==========================================================
# Hostel Master Permission
# ==========================================================

class IsHostelMaster(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="HOSTEL_MASTER",
            is_active=True,
        ).exists()


# ==========================================================
# Hostel Warden Permission
# ==========================================================

class IsHostelWarden(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="HOSTEL_WARDEN",
            is_active=True,
        ).exists()


# ==========================================================
# Transport Officer Permission
# ==========================================================

class IsTransportOfficer(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="TRANSPORT_OFFICER",
            is_active=True,
        ).exists()


# ==========================================================
# Store Keeper Permission
# ==========================================================

class IsStoreKeeper(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="STORE_KEEPER",
            is_active=True,
        ).exists()


# ==========================================================
# Human Resource Officer Permission
# ==========================================================

class IsHumanResourceOfficer(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="HR_OFFICER",
            is_active=True,
        ).exists()


# ==========================================================
# Guidance and Counseling Permission
# ==========================================================

class IsGuidanceCounselor(BasePermission):

    def has_permission(self, request, view):

        user = request.user

        if not user.is_authenticated:
            return False

        return user.user_roles.filter(
            role__code="GUIDANCE_COUNSELOR",
            is_active=True,
        ).exists()


from rest_framework.permissions import SAFE_METHODS, BasePermission


# ==========================================================
# Read Only Permission
# ==========================================================

class ReadOnly(BasePermission):
    """
    Allows only GET, HEAD and OPTIONS requests.
    """

    def has_permission(self, request, view):

        return request.method in SAFE_METHODS


# ==========================================================
# Owner Or Read Only Permission
# ==========================================================

class IsOwnerOrReadOnly(BasePermission):
    """
    Object owner has full access.
    Others have read-only access.
    """

    def has_permission(self, request, view):

        return (
            request.user
            and request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):

        if request.method in SAFE_METHODS:
            return True

        if hasattr(obj, "user"):
            return obj.user == request.user

        if hasattr(obj, "owner"):
            return obj.owner == request.user

        if hasattr(obj, "created_by"):
            return obj.created_by == request.user

        return False


# ==========================================================
# Self Or Administrator Permission
# ==========================================================

class IsSelfOrAdmin(BasePermission):
    """
    User can manage their own record.
    Administrators can manage any record.
    """

    def has_permission(self, request, view):

        return (
            request.user
            and request.user.is_authenticated
        )

    def has_object_permission(self, request, view, obj):

        user = request.user

        if user.is_superuser:
            return True

        if user.user_roles.filter(
            role__code="ADMIN",
            is_active=True,
        ).exists():
            return True

        return obj == user


# ==========================================================
# Administrator Or Read Only
# ==========================================================

class AdminOrReadOnly(BasePermission):
    """
    Everyone can read.
    Only administrators can modify.
    """

    def has_permission(self, request, view):

        if request.method in SAFE_METHODS:
            return True

        user = request.user

        if not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        return user.user_roles.filter(
            role__code="ADMIN",
            is_active=True,
        ).exists()


# ==========================================================
# Teacher Or Read Only
# ==========================================================

class TeacherOrReadOnly(BasePermission):
    """
    Everyone can read.
    Teachers and administrators can modify.
    """

    def has_permission(self, request, view):

        if request.method in SAFE_METHODS:
            return True

        user = request.user

        if not user.is_authenticated:
            return False

        if user.is_superuser:
            return True

        return user.user_roles.filter(
            role__code__in=[
                "ADMIN",
                "PRINCIPAL",
                "VICE_PRINCIPAL",
                "TEACHER",
            ],
            is_active=True,
        ).exists()


# ==========================================================
# Staff Only Permission
# ==========================================================

class StaffOnly(BasePermission):
    """
    Allows authenticated staff members only.
    """

    def has_permission(self, request, view):

        user = request.user

        return (
            user.is_authenticated
            and user.is_staff
        )


# ==========================================================
# Active User Required
# ==========================================================

class ActiveUserRequired(BasePermission):
    """
    User account must be active.
    """

    def has_permission(self, request, view):

        user = request.user

        return (
            user.is_authenticated
            and user.is_active
        )


# ==========================================================
# Unlocked User Required
# ==========================================================

class UnlockedUserRequired(BasePermission):
    """
    User account must not be locked.
    """

    def has_permission(self, request, view):

        user = request.user

        return (
            user.is_authenticated
            and not user.is_locked
        )


# ==========================================================
# Superuser Only
# ==========================================================

class IsSuperUser(BasePermission):
    """
    Superusers only.
    """

    def has_permission(self, request, view):

        return (
            request.user.is_authenticated
            and request.user.is_superuser
        )


# ==========================================================
# Active Staff Required
# ==========================================================

class ActiveStaffRequired(BasePermission):
    """
    User must be active and a staff member.
    """

    def has_permission(self, request, view):

        user = request.user

        return (
            user.is_authenticated
            and user.is_active
            and user.is_staff
        )

from rest_framework.permissions import BasePermission

from .models import Permission


# ==========================================================
# Has Any Role
# ==========================================================

class HasAnyRole(BasePermission):
    """
    Grant access if the user has at least one of the
    roles defined in the view.
    """

    def has_permission(self, request, view):

        roles = getattr(view, "required_roles", [])

        if not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        return request.user.user_roles.filter(
            role__code__in=roles,
            is_active=True,
        ).exists()


# ==========================================================
# Has All Roles
# ==========================================================

class HasAllRoles(BasePermission):
    """
    Grant access only if the user has all required roles.
    """

    def has_permission(self, request, view):

        roles = getattr(view, "required_roles", [])

        if not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        user_roles = set(

            request.user.user_roles.filter(
                is_active=True
            ).values_list(
                "role__code",
                flat=True,
            )

        )

        return set(roles).issubset(user_roles)


# ==========================================================
# Has Any Permission
# ==========================================================

class HasAnyPermission(BasePermission):
    """
    Grant access if the user has at least one
    permission defined in the view.
    """

    def has_permission(self, request, view):

        permissions = getattr(
            view,
            "required_permissions",
            [],
        )

        if not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        return Permission.objects.filter(
            code__in=permissions,
            is_active=True,
            permission_roles__role__users__user=request.user,
            permission_roles__role__users__is_active=True,
        ).exists()


# ==========================================================
# Has All Permissions
# ==========================================================

class HasAllPermissions(BasePermission):
    """
    Grant access only if the user has every permission
    required by the view.
    """

    def has_permission(self, request, view):

        permissions = getattr(
            view,
            "required_permissions",
            [],
        )

        if not request.user.is_authenticated:
            return False

        if request.user.is_superuser:
            return True

        user_permissions = set(

            Permission.objects.filter(
                permission_roles__role__users__user=request.user,
                permission_roles__role__users__is_active=True,
                is_active=True,
            ).values_list(
                "code",
                flat=True,
            )

        )

        return set(permissions).issubset(user_permissions)


# ==========================================================
# User Management Permission
# ==========================================================

class CanManageUsers(HasAnyPermission):

    permission_code = "MANAGE_USERS"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_USERS",
        ]

        return super().has_permission(
            request,
            view,
        )


# ==========================================================
# Academic Management Permission
# ==========================================================

class CanManageAcademics(HasAnyPermission):

    permission_code = "MANAGE_ACADEMICS"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_ACADEMICS",
        ]

        return super().has_permission(
            request,
            view,
        )


# ==========================================================
# Examination Management Permission
# ==========================================================

class CanManageExaminations(HasAnyPermission):

    permission_code = "MANAGE_EXAMINATIONS"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_EXAMINATIONS",
        ]

        return super().has_permission(
            request,
            view,
        )


# ==========================================================
# Fee Management Permission
# ==========================================================

class CanManageFees(HasAnyPermission):

    permission_code = "MANAGE_FEES"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_FEES",
        ]

        return super().has_permission(
            request,
            view,
        )


# ==========================================================
# Attendance Management Permission
# ==========================================================

class CanManageAttendance(HasAnyPermission):

    permission_code = "MANAGE_ATTENDANCE"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_ATTENDANCE",
        ]

        return super().has_permission(
            request,
            view,
        )


# ==========================================================
# Reports Permission
# ==========================================================

class CanViewReports(HasAnyPermission):

    permission_code = "VIEW_REPORTS"

    def has_permission(self, request, view):

        view.required_permissions = [
            "VIEW_REPORTS",
        ]

        return super().has_permission(
            request,
            view,
        )


# ==========================================================
# Student Management Permission
# ==========================================================

class CanManageStudents(HasAnyPermission):

    permission_code = "MANAGE_STUDENTS"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_STUDENTS",
        ]

        return super().has_permission(request, view)


# ==========================================================
# Teacher Management Permission
# ==========================================================

class CanManageTeachers(HasAnyPermission):

    permission_code = "MANAGE_TEACHERS"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_TEACHERS",
        ]

        return super().has_permission(request, view)


# ==========================================================
# Library Management Permission
# ==========================================================

class CanManageLibrary(HasAnyPermission):

    permission_code = "MANAGE_LIBRARY"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_LIBRARY",
        ]

        return super().has_permission(request, view)


# ==========================================================
# Hostel Management Permission
# ==========================================================

class CanManageHostel(HasAnyPermission):

    permission_code = "MANAGE_HOSTEL"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_HOSTEL",
        ]

        return super().has_permission(request, view)


# ==========================================================
# Transport Management Permission
# ==========================================================

class CanManageTransport(HasAnyPermission):

    permission_code = "MANAGE_TRANSPORT"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_TRANSPORT",
        ]

        return super().has_permission(request, view)


# ==========================================================
# Human Resource Management Permission
# ==========================================================

class CanManageHR(HasAnyPermission):

    permission_code = "MANAGE_HR"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_HR",
        ]

        return super().has_permission(request, view)


# ==========================================================
# Payroll Management Permission
# ==========================================================

class CanManagePayroll(HasAnyPermission):

    permission_code = "MANAGE_PAYROLL"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_PAYROLL",
        ]

        return super().has_permission(request, view)


# ==========================================================
# Inventory Management Permission
# ==========================================================

class CanManageInventory(HasAnyPermission):

    permission_code = "MANAGE_INVENTORY"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_INVENTORY",
        ]

        return super().has_permission(request, view)


# ==========================================================
# Timetable Management Permission
# ==========================================================

class CanManageTimetable(HasAnyPermission):

    permission_code = "MANAGE_TIMETABLE"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_TIMETABLE",
        ]

        return super().has_permission(request, view)


# ==========================================================
# System Administration Permission
# ==========================================================

class CanManageSystem(HasAnyPermission):

    permission_code = "MANAGE_SYSTEM"

    def has_permission(self, request, view):

        view.required_permissions = [
            "MANAGE_SYSTEM",
        ]

        return super().has_permission(request, view)


# ==========================================================
# Module Exports
# ==========================================================

__all__ = [

    # Base
    "HasPermission",
    "IsAuthenticatedUser",

    # Administrative Roles
    "IsAdministrator",
    "IsPrincipal",
    "IsVicePrincipal",

    # Academic Roles
    "IsTeacher",
    "IsClassTeacher",
    "IsExaminationOfficer",
    "IsRegistrar",

    # Finance Roles
    "IsAccountant",
    "IsBursar",

    # Student Services
    "IsStudent",
    "IsParent",
    "IsReceptionist",
    "IsSchoolNurse",
    "IsGuidanceCounselor",

    # Operational Roles
    "IsICTOfficer",
    "IsLibrarian",
    "IsTransportOfficer",
    "IsHostelMaster",
    "IsHostelWarden",
    "IsStoreKeeper",
    "IsHeadOfDepartment",
    "IsDisciplineMaster",
    "IsHumanResourceOfficer",

    # Generic Permissions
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

    # Role & Permission Helpers
    "HasAnyRole",
    "HasAllRoles",
    "HasAnyPermission",
    "HasAllPermissions",

    # Module Permissions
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
from rest_framework.permissions import BasePermission


class CanManageSystem(BasePermission):
    """
    Allows access only to system administrators.
    """

    message = "You do not have permission to manage the system."

    def has_permission(self, request, view):

        user = request.user

        return (
            user.is_authenticated
            and (
                user.is_superuser
                or user.is_staff
                or user.has_perm("core.manage_system")
            )
        )