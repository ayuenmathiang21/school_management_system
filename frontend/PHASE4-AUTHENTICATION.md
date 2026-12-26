# Phase 4 — Authentication

Implemented against the existing Django JWT API.

## Completed

- JWT login with access + refresh tokens.
- Automatic access-token refresh after HTTP 401 responses.
- Refresh-token rotation support when Django returns a new refresh token.
- Authentication restoration after browser reload using the refresh token.
- Logout through the Django logout endpoint followed by local token cleanup.
- Protected routes.
- Permission-aware routes remain separate from authentication.
- Auth context exposes user, authentication state, roles, permissions and admin state.
- User profile retrieval and profile update.
- Change-password page.
- Forgot-password flow.
- Reset-password flow.
- Email-verification flow already present and retained.
- Loading, error and success states for authentication pages.
- Redirect back to the originally requested protected route after login.

## Security notes

The Django backend remains the security authority. Frontend route guards only control UI/navigation.

The existing implementation stores JWT tokens in browser storage because the current backend exposes JWT tokens directly to the frontend. No Django backend changes were made. Production deployment should use HTTPS and a backend architecture capable of HttpOnly secure cookies if stronger token-storage protection is required.

## Backend endpoints used

- POST `/api/login/`
- POST `/api/logout/`
- POST `/api/token/refresh/`
- GET/PUT `/api/profile/`
- POST `/api/change-password/`
- POST `/api/password-reset/request/`
- POST `/api/password-reset/confirm/`
- POST `/api/email-verification/request/`
- POST `/api/email-verification/confirm/`
