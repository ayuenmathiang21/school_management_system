# Phase 6 — Role & Permission System

## Authorization source of truth
The Django backend remains authoritative. The frontend only controls navigation/UI visibility and route guards; API requests remain protected by Django.

## Canonical permissions
The frontend uses the exact backend permission codes:
- MANAGE_STUDENTS
- MANAGE_TEACHERS
- MANAGE_ACADEMICS
- MANAGE_ATTENDANCE
- MANAGE_EXAMINATIONS
- MANAGE_FEES
- VIEW_REPORTS
- MANAGE_LIBRARY
- MANAGE_HOSTEL
- MANAGE_TRANSPORT
- MANAGE_HR
- MANAGE_PAYROLL
- MANAGE_INVENTORY
- MANAGE_TIMETABLE
- MANAGE_SYSTEM
- MANAGE_USERS

## Roles
Role codes are aligned with the backend role codes, including ADMIN, PRINCIPAL, TEACHER, ACCOUNTANT, BURSAR, REGISTRAR, PARENT, STUDENT, and the other defined system roles.

## Guards
- `PermissionRoute` supports any/all permission checks and role checks.
- `PermissionGate` provides component-level conditional rendering.
- `useAuthorization` provides typed `can`, `canAny`, `canAll`, `inRole`, and `inAnyRole` helpers.
- Users navigation requires MANAGE_USERS or administrator status.
- Settings remains administrator-only because the backend system endpoints use Django `IsAdminUser`.

## Backend semantics
`is_superuser` bypasses custom RBAC permission checks. Administrator-only backend endpoints rely on Django's `IsAdminUser`, so the frontend does not treat a role named ADMIN as sufficient for those endpoints unless the backend also grants the corresponding Django admin status.
