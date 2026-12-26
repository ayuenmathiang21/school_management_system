# Phase 7 — Dashboard

Implemented the dashboard against the existing Django backend without inventing endpoints or data.

## Backend endpoints used
- GET /api/dashboard/overview/
- GET /api/dashboard/summary/
- GET /api/dashboard/recent-activity/
- GET /api/system-health/

## Dashboard sections
- Live KPI cards for students, teachers, classes, attendance, exams, invoices, payments, outstanding balance.
- Recent activity from ActivityLog.
- System health from the backend health endpoint.
- Administration snapshot from dashboard summary.
- Permission-aware quick actions.
- Notification callout.
- Refresh action with partial-failure handling.
- Responsive layout for desktop, tablet and mobile.

## Data integrity
All displayed values come from backend responses. No fake statistics, chart series, or calculated business metrics were introduced. The only derived display value is the active-student percentage, calculated from the two backend student counts.
