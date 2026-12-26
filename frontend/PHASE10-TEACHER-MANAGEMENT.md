# Phase 10 — Teacher Management

Implemented Teacher Management with React + TypeScript against the existing Django API.

## Teacher endpoints
- GET/POST `/api/teachers/`
- GET/PUT/PATCH/DELETE `/api/teachers/{id}/`
- POST `/api/teachers/{id}/activate/`
- POST `/api/teachers/{id}/suspend/`
- POST `/api/teachers/{id}/resign/`
- POST `/api/teachers/{id}/retire/`
- POST `/api/teachers/{id}/terminate/`
- CRUD `/api/teacher-qualifications/`
- CRUD `/api/teacher-experiences/`
- CRUD `/api/teacher-documents/`
- CRUD `/api/teacher-emergency-contacts/`
- GET `/api/teacher-status-history/`

## Academic integrations
Teacher details use the backend's existing filters:
- `/api/teacher-subject-assignments/?teacher={id}`
- `/api/class-teacher-assignments/?teacher={id}`
- `/api/timetables/?teacher={id}`

## Notes
Teacher create/update uses multipart form data because the backend accepts photo uploads. No new backend endpoints or fake data were introduced.
