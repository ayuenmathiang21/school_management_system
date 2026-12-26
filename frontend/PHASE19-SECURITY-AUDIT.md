# Phase 19 — Security Audit

## Completed

- Moved access and refresh JWT storage from `localStorage` to `sessionStorage` to reduce persistent token exposure.
- Kept refresh-token handling centralized in the Axios authentication layer.
- Removed application-source console warnings/logging from the environment and student form paths used by the audit.
- Added `.env`/local environment files to `.gitignore` while retaining `.env.example`.
- Added a strict referrer policy to the HTML shell.
- Added a static security audit command: `npm run security:audit`.
- Audited source for unsafe HTML sinks and hard-coded secrets.

## Important limitation

The frontend still receives JWTs from the existing Django authentication API. Because the current backend contract does not expose an HttpOnly-cookie authentication flow, this phase does not invent one. `sessionStorage` reduces persistence compared with `localStorage`, but it does not make tokens immune to an XSS exploit. The backend should be upgraded to secure HttpOnly cookies if that architecture is desired.

## Verification

Run:

```bash
npm run security:audit
```

Then, after installing dependencies:

```bash
npm run qa
npm run lint
npm run build
```
