# API Gap Resolution

No speculative API endpoints were added.

The original frontend requirements name several report screens rather than actual backend endpoints. They are now classified as compositions of real APIs:

- Attendance reports -> attendance summary/statistics and record endpoints.
- Examination reports -> student marks, report cards, grade distribution/rankings/statistics and examination dashboard endpoints.
- Fee reports -> financial administration summaries, balances, payments, receipts, outstanding and overdue endpoints.
- Student fee statements -> student balance/payment/receipt endpoints.
- School information -> `/api/school-information/`.
- System settings -> `/api/system-settings/` and existing configuration endpoints.

If a future screen requires an aggregate that cannot be produced from these existing responses, it must be added to Django first rather than simulated in React.
