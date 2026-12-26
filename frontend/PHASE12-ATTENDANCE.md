# Phase 12 — Attendance

Implemented attendance interfaces using the existing Django REST Framework endpoints.

## Student attendance
- Attendance sessions CRUD
- Student attendance records CRUD
- Session -> records action
- Filters by date, student, session, and status
- Status values: Present, Absent, Late, Excused

## Teacher attendance
- CRUD
- Filters by date, teacher, and status
- Status values: Present, Absent, Late, Leave

## Summary
- Backend summary list
- Student filtering
- Backend-calculated attendance percentage is displayed as returned

## Endpoints
- /api/attendance-sessions/
- /api/attendance-sessions/{id}/records/
- /api/attendance-records/
- /api/attendance-records/by_student/
- /api/attendance-records/summary/
- /api/teacher-attendance/
- /api/teacher-attendance/by_teacher/
- /api/teacher-attendance/summary/
- /api/attendance-summary/
- /api/attendance-summary/by_student/
- /api/attendance-summary/statistics/

No fake attendance data or unsupported endpoint was added.
