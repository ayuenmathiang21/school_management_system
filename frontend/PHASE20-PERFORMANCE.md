# Phase 20 — Performance Optimization

## Completed

- Added route-level code splitting with React.lazy for application pages.
- Added a Suspense route loading boundary so the initial bundle does not eagerly load every module.
- Added a short-lived GET response cache in the centralized Axios client (15 seconds).
- GET cache is automatically invalidated after non-GET mutations to avoid stale CRUD screens.
- Added 300ms search debouncing to the reusable ResourceListPage to reduce request volume while typing.
- Added a standalone performance audit that does not require node_modules.

## Design decisions

The cache is intentionally short-lived and centralized. Mutation responses invalidate cached GET data, so the optimization does not turn normal CRUD screens into permanently stale views.

No backend endpoints, business rules, authentication rules, or permissions were changed.

## Verification

Run:

```bash
npm run performance:audit
```

Then, after installing dependencies:

```bash
npm run lint
npm run build
```

The production build should be treated as unverified until those dependency-backed commands complete successfully.
