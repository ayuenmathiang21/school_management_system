# Phase 18 — Testing & Quality Assurance

## Scope

This phase adds a dependency-free static QA smoke-test layer for the React + TypeScript frontend. It verifies critical project structure and catches common integration regressions without inventing backend behavior.

## Automated smoke checks

Run:

```bash
npm run qa
```

The check verifies:

- Core TypeScript/Vite configuration exists
- Environment configuration exists
- API endpoint registry exists
- Authorization constants exist
- Required major application routes exist
- Major API endpoint groups exist
- Required permission constants are present
- Responsive CSS media queries exist
- Reduced-motion support exists
- Coarse-pointer/touch target support exists
- Mobile horizontal-overflow handling exists
- Mobile 16px form-control protection exists
- Build and lint scripts exist
- API base URL is environment-configurable
- No hard-coded password values are present in source
- No duplicate literal React routes exist

## Result

The Phase 18 smoke test passed all checks.

Production TypeScript/Vite compilation is still dependent on successfully installing the project's npm dependencies. A full build must be reported separately and must not be represented as passed unless `npm run build` actually completes successfully.

## Manual acceptance test

After installing dependencies and starting Django + Vite, test at:

- 1440px desktop
- 1024px tablet/landscape
- 768px tablet
- 390px mobile
- 320px narrow mobile

Check:

- Login/logout
- Protected routes
- Permission denial
- Dashboard loading/error states
- Student CRUD
- Parent/guardian CRUD
- Teacher CRUD
- Academic CRUD
- Attendance entry and summaries
- Examination/results workflows
- Fee management
- Reports
- User management
- Notifications
- Settings
- Mobile navigation
- Tables/forms/modals on small screens

## Limitations

This environment did not complete `npm install` within the available execution window, so this phase does not claim a successful production build. The dependency-free QA smoke test is independently runnable with Node.
