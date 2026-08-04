from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    FeeCategoryViewSet,
    PaymentMethodViewSet,
    FeeStructureViewSet,
    DiscountViewSet,
    ScholarshipViewSet,
    FeeWaiverViewSet,
    StudentFeeViewSet,
    InvoiceViewSet,
    InvoiceItemViewSet,
    PaymentViewSet,
    ReceiptViewSet,
    FineViewSet,
    StudentBalanceViewSet,
    FinancialAdministrationViewSet,
)

router = DefaultRouter()

# ==========================================================
# Master Data
# ==========================================================

router.register(
    r"fee-categories",
    FeeCategoryViewSet,
    basename="fee-category",
)

router.register(
    r"payment-methods",
    PaymentMethodViewSet,
    basename="payment-method",
)

router.register(
    r"fee-structures",
    FeeStructureViewSet,
    basename="fee-structure",
)

router.register(
    r"discounts",
    DiscountViewSet,
    basename="discount",
)

router.register(
    r"scholarships",
    ScholarshipViewSet,
    basename="scholarship",
)

router.register(
    r"fee-waivers",
    FeeWaiverViewSet,
    basename="fee-waiver",
)

# ==========================================================
# Student Fees
# ==========================================================

router.register(
    r"student-fees",
    StudentFeeViewSet,
    basename="student-fee",
)

# ==========================================================
# Billing
# ==========================================================

router.register(
    r"invoices",
    InvoiceViewSet,
    basename="invoice",
)

router.register(
    r"invoice-items",
    InvoiceItemViewSet,
    basename="invoice-item",
)

router.register(
    r"payments",
    PaymentViewSet,
    basename="payment",
)

router.register(
    r"receipts",
    ReceiptViewSet,
    basename="receipt",
)

router.register(
    r"fines",
    FineViewSet,
    basename="fine",
)

router.register(
    r"student-balances",
    StudentBalanceViewSet,
    basename="student-balance",
)

# ==========================================================
# Administration
# ==========================================================

router.register(
    r"financial-administration",
    FinancialAdministrationViewSet,
    basename="financial-administration",
)

urlpatterns = [
    path("", include(router.urls)),
]