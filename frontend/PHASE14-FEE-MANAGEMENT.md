# Phase 14 — Fee Management

Fee Management now uses the existing Django fee endpoints for all resources: fee categories, payment methods, fee structures, discounts, scholarships, waivers, student fees, invoices, invoice items, payments, receipts, fines and student balances.

CRUD pages use Django REST Framework OPTIONS metadata to discover writable serializer fields and choices instead of inventing backend field names. Receipt records are read-only.

Financial Administration uses the existing revenue_summary, payment_summary, outstanding_students, overdue_invoices, bulk_recalculate_balances and check_overdue_invoices endpoints.

All routes remain protected by MANAGE_FEES through the existing authorization layer.
