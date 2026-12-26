# Phase 16 — User Management

Implemented on top of Phase 15.

Resources: Users, Roles, Permissions, User Roles, Role Permissions, User Sessions, Login Attempts, Audit Logs.

Endpoints use the existing Django resources: `/api/users/`, `/api/roles/`, `/api/permissions/`, `/api/user-roles/`, `/api/role-permissions/`, `/api/user-sessions/`, `/api/login-attempts/`, `/api/audit-logs/`, plus user lock/unlock/reset-password actions.

CRUD forms derive writable fields and choices from Django REST Framework OPTIONS metadata. Password/token fields are excluded from list rendering. `/users/*` remains protected by `MANAGE_USERS`.
