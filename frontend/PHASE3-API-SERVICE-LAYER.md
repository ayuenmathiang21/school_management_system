# Phase 3 — API Service Layer

## Status

Complete.

## Scope

This phase establishes the production API boundary between React and the existing Django REST Framework backend. It does not implement feature-page UI.

## Architecture

- `src/api/endpoints.ts` — canonical endpoint registry verified against Django URLs and ViewSet actions.
- `src/api/axios.ts` — Axios instance, environment-driven base URL, bearer authentication, concurrent refresh locking, refresh-token rotation, and auth-expiry handling.
- `src/api/crud.ts` — reusable service for DRF `ModelViewSet` CRUD resources plus blob downloads.
- `src/api/services/*` — feature-specific API services and custom Django actions.
- `src/api/error.ts` — normalized API errors and DRF field-validation errors.

## Important design rule

Only Django `ModelViewSet` resources use `createCrudService`. Django `APIView` and plain `ViewSet` endpoints are exposed as explicit action methods instead. This prevents the frontend from pretending that dashboard/administration endpoints support CRUD operations when they do not.

## Corrected backend action mapping

- Students: `graduate`, `suspend`, `withdraw`, `activate`.
- Teachers: `activate`, `suspend`, `resign`, `retire`, `terminate`.
- Academics: academic-year `set_current`, section `students`, subject `teachers`, teacher-assignment filters, enrollment filters, promotion `apply`, timetable filters.
- Attendance: session `records`, records `by_student` and `summary`, teacher attendance `by_teacher` and `summary`, attendance summary `by_student` and `statistics`.
- Examinations: exam schedules, schedule filters, grade filters, mark filters/statistics, report-card rankings/statistics, result publication, examination dashboard actions.
- Fees: invoice items/check-overdue/payments, student payments/receipts, balances, and financial administration actions.
- Core: user lock/unlock/reset-password, notification read/unread, session termination, active settings.

## Uploads

`fileApi.upload()` uses `FormData` without manually setting `Content-Type`, allowing Axios/the browser to generate the required multipart boundary.

## Query handling

List methods accept the shared `QueryParams` shape for DRF page-number pagination, search, ordering, and resource-specific filters. Custom GET actions also accept query parameters where the backend accepts them.

## No fake APIs

No new Django endpoint was invented. The service layer only references routes confirmed in the uploaded backend URL configuration or `@action` declarations.

## Build verification

A production build was attempted. It is currently blocked by an incomplete `node_modules` installation in the provided working environment: TypeScript reports missing `vite/client` and `node` type definitions. `npm ci --ignore-scripts` also exceeded the execution limit. This is an environment/dependency-installation issue, not a claimed successful build.
