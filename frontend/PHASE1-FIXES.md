# Phase 1 Fixes — Frontend/Backend Contract Alignment

The frontend remains React + TypeScript.

## Resolved

1. **Permission constants now match the backend's canonical permission codes.**
   - `MANAGE_STUDENTS`
   - `MANAGE_TEACHERS`
   - `MANAGE_ACADEMICS`
   - `MANAGE_ATTENDANCE`
   - `MANAGE_EXAMINATIONS`
   - `MANAGE_FEES`
   - `VIEW_REPORTS`
   - `MANAGE_USERS`
   - `MANAGE_SYSTEM`
   - Other backend management permissions are also represented.

2. **Backend `IsAdminUser` behavior is represented separately.**
   User and system-settings routes use `adminOnly` rather than inventing `CORE_USERS_VIEW` or `CORE_SETTINGS_VIEW` permissions.

3. **Notifications no longer require a fabricated permission.**
   The backend exposes notifications to authenticated users and scopes non-staff results to the recipient.

4. **Generic module routing has been removed.**
   Routes are now explicit and map to backend resources directly.

5. **Dedicated feature page files have been added** for the backend-supported academic, attendance, examination, fee, teacher, parent, user, settings and notification resources.

6. **Existing API services are reused.**
   No fake API endpoint was introduced.

7. **Requested features without dedicated report endpoints are mapped only to real backend APIs.**
   - Attendance reporting uses attendance summary/statistics APIs.
   - Fee reporting uses financial administration, balance, payment and receipt APIs.
   - Examination reporting uses marks, report-card and examination-dashboard APIs.
   - Student-related information uses the student and related-resource APIs.
   - School/system settings use the existing school-information/system-settings APIs.

8. **No fake data is introduced.**

## Deliberately not invented

The backend does not expose a dedicated endpoint for every possible report name in the original frontend specification. This fix therefore does not create fake endpoints. Phase 2 should compose supported backend APIs into report screens and clearly label any report that cannot be produced from existing backend data.

## TypeScript decision

The existing project remains TypeScript. No JavaScript conversion is performed.
