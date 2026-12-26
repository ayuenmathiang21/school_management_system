# Phase 2 — React + TypeScript Architecture

## Status

Phase 2 establishes the production frontend foundation without implementing business features. Existing working code is preserved.

## Decisions

- React 19 + TypeScript
- Vite
- React Router
- Axios
- Context API for authentication/session state
- Feature-based modules under `src/features`
- Centralized API layer under `src/api`
- Centralized environment configuration under `src/config`
- Centralized route vocabulary under `src/routes/routePaths.ts`
- Backend remains the source of truth for data, permissions, validation and workflows

## Structure

```text
src/
├── api/              Django API client and service layer
├── app/              application composition/providers
├── assets/           static assets
├── components/       reusable UI primitives
├── config/           runtime/environment configuration
├── constants/        backend-aligned constants
├── context/          cross-cutting React context
├── features/         business-domain modules
├── hooks/            reusable React hooks
├── layouts/          authenticated/unauthenticated layouts
├── pages/            shared/legacy pages retained during migration
├── routes/           route guards and canonical route paths
├── styles/           global styling
├── types/            shared API/domain TypeScript types
└── utils/            framework-independent helpers
```

## Feature boundary

Each feature owns its business pages and feature-specific code. Reusable UI belongs in `src/components`; Django communication belongs in `src/api` services.

## Environment

- `VITE_API_BASE_URL`
- `VITE_APP_NAME`
- `VITE_APP_VERSION`

No Django secret, database credential, private API credential, or server secret belongs in the frontend bundle.

## Completion criteria

- TypeScript retained.
- Existing authentication provider preserved.
- API base URL centralized.
- Route vocabulary centralized.
- Feature boundaries established.
- Existing backend-aligned API services retained.
- No fake business data introduced.
