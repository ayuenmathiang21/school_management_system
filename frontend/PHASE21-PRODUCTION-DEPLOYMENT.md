# Phase 21 — Production Build & Deployment Preparation

## Scope

Phase 21 prepares the React + TypeScript frontend for production deployment without changing the Django backend.

## Changes

- Added a production environment template: `.env.production.example`.
- Production builds now fail fast when `VITE_API_BASE_URL` is missing.
- Enabled CSS minification and disabled production source maps.
- Added Docker multi-stage production build.
- Added Nginx SPA routing for React Router.
- Added immutable caching for Vite hashed assets.
- Added frontend security headers at the Nginx layer.
- Added a container health check.
- Added `npm run deployment:audit`.
- Changed the document title to use `VITE_APP_NAME`.

## Deployment

### Standard static hosting

1. Copy `.env.production.example` to the deployment platform's environment configuration.
2. Set `VITE_API_BASE_URL` to the deployed Django REST API URL.
3. Run `npm ci`.
4. Run `npm run build`.
5. Deploy the generated `dist/` directory.
6. Configure the host to rewrite unknown application routes to `/index.html`.

### Docker

Build with:

`docker build --build-arg VITE_API_BASE_URL=https://api.example.com/api -t school-management-frontend:latest .`

Run with:

`docker run --rm -p 8080:80 school-management-frontend:latest`

Then open `http://localhost:8080`.

## Backend requirements before production

The Django API must allow the deployed frontend origin through CORS/CSRF configuration as appropriate for its authentication design. HTTPS should be used for both frontend and backend in production.

Do not put Django secrets, JWT signing keys, database credentials, or private keys in Vite environment variables. `VITE_*` values are public to the browser.

## Verification

Run:

`npm run deployment:audit`

Then, in an environment with dependencies installed:

`npm run qa`

`npm run security:audit`

`npm run performance:audit`

`npm run lint`

`npm run build`

The production build must be verified in a real Node/npm environment before release.
