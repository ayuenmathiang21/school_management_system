# Phase 5 — Layouts and Navigation

Implemented on the existing React + TypeScript frontend.

## Included
- Responsive authenticated application shell
- Permission-aware grouped sidebar
- Mobile sidebar with overlay and close control
- Sticky top navigation
- Profile menu with Profile, Change Password, and Sign out
- Breadcrumb navigation based on the current route
- Email-verification reminder using the real authentication state
- Admin-only Users and Settings navigation
- Responsive authentication shell
- Footer

## Authorization
Navigation visibility uses the existing backend permission vocabulary through `useAuth().hasPermission()`. Django remains the final authorization authority.

## Backend integration
No new endpoints were introduced. The layout consumes the existing authentication context and routes.
