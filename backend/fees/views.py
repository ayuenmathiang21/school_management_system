from decimal import Decimal

from django.db.models import Sum, Count, Q
from django_filters.rest_framework import DjangoFilterBackend
from datetime import date
from rest_framework import viewsets

from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import (
    FeeCategory,
    PaymentMethod,
    FeeStructure,
    Discount,
    Scholarship,
    FeeWaiver,
    StudentFee,
    Invoice,
    InvoiceItem,
    Payment,
    Receipt,
    Fine,
    StudentBalance,
)

from .serializers import (
    FeeCategorySerializer,
    PaymentMethodSerializer,
    FeeStructureSerializer,
    DiscountSerializer,
    ScholarshipSerializer,
    FeeWaiverSerializer,
    StudentFeeSerializer,
    InvoiceSerializer,
    InvoiceCreateSerializer,
    InvoiceItemSerializer,
    PaymentSerializer,
    PaymentCreateSerializer,
    ReceiptSerializer,
    FineSerializer,
    StudentBalanceSerializer,
    FinancialDashboardSerializer,
)

from .services import (
    InvoiceService,
    PaymentService,
    BalanceService,
    FineService,
)


# ==========================================================
# Discount ViewSet
# ==========================================================

class DiscountViewSet(viewsets.ModelViewSet):

    queryset = (
        Discount.objects
        .select_related(
            "student",
            "created_by",
        )
    )

    serializer_class = DiscountSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "student",
        "discount_type",
        "is_active",
    ]

    search_fields = [
        "student__first_name",
        "student__last_name",
        "name",
        "reason",
    ]

    ordering_fields = [
        "start_date",
        "end_date",
        "created_at",
    ]

    ordering = [
        "-created_at",
    ]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


# ==========================================================
# Scholarship ViewSet
# ==========================================================

class ScholarshipViewSet(viewsets.ModelViewSet):

    queryset = (
        Scholarship.objects
        .select_related("student")
    )

    serializer_class = ScholarshipSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "student",
        "is_active",
    ]

    search_fields = [
        "student__first_name",
        "student__last_name",
        "name",
        "sponsor",
    ]

    ordering_fields = [
        "start_date",
        "end_date",
        "created_at",
    ]

    ordering = [
        "-created_at",
    ]


# ==========================================================
# Fee Waiver ViewSet
# ==========================================================

class FeeWaiverViewSet(viewsets.ModelViewSet):

    queryset = (
        FeeWaiver.objects
        .select_related(
            "student",
            "fee_category",
            "approved_by",
        )
    )

    serializer_class = FeeWaiverSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "student",
        "fee_category",
        "is_active",
    ]

    search_fields = [
        "student__first_name",
        "student__last_name",
        "reason",
        "fee_category__name",
    ]

    ordering_fields = [
        "approval_date",
        "created_at",
    ]

    ordering = [
        "-approval_date",
    ]

    def perform_create(self, serializer):
        serializer.save(
            approved_by=self.request.user
        )


# ==========================================================
# Student Fee ViewSet
# ==========================================================

class StudentFeeViewSet(viewsets.ModelViewSet):

    queryset = (
        StudentFee.objects
        .select_related(
            "student",
            "fee_structure",
            "fee_structure__academic_year",
            "fee_structure__school_class",
            "fee_structure__fee_category",
            "created_by",
        )
    )

    serializer_class = StudentFeeSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "student",
        "status",
        "fee_structure__academic_year",
        "fee_structure__school_class",
        "fee_structure__fee_category",
    ]

    search_fields = [
        "student__first_name",
        "student__last_name",
        "fee_structure__fee_category__name",
    ]

    ordering_fields = [
        "assigned_date",
        "assigned_amount",
    ]

    ordering = [
        "-assigned_date",
    ]

    def perform_create(self, serializer):
        serializer.save(
            created_by=self.request.user
        )

# ==========================================================
# Invoice ViewSet
# ==========================================================

class InvoiceViewSet(viewsets.ModelViewSet):

    queryset = (
        Invoice.objects
        .select_related(
            "student",
            "created_by",
        )
        .prefetch_related(
            "items",
            "payments",
            "fines",
        )
    )

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "student",
        "status",
        "issue_date",
        "due_date",
    ]

    search_fields = [
        "invoice_number",
        "student__first_name",
        "student__last_name",
    ]

    ordering_fields = [
        "issue_date",
        "due_date",
        "total_amount",
        "balance",
    ]

    ordering = [
        "-issue_date",
    ]

    def get_serializer_class(self):

        if self.action == "create":
            return InvoiceCreateSerializer

        return InvoiceSerializer

    def perform_create(self, serializer):
        serializer.save()

    @action(
        detail=True,
        methods=["get"],
    )
    def items(self, request, pk=None):

        invoice = self.get_object()

        serializer = InvoiceItemSerializer(
            invoice.items.all(),
            many=True,
        )

        return Response(serializer.data)

    @action(
        detail=True,
        methods=["post"],
    )
    def check_overdue(self, request, pk=None):

        invoice = self.get_object()

        FineService.apply_overdue_fine(
            invoice
        )

        serializer = InvoiceSerializer(invoice)

        return Response(serializer.data)

    @action(
        detail=True,
        methods=["get"],
    )
    def payments(self, request, pk=None):

        invoice = self.get_object()

        serializer = PaymentSerializer(
            invoice.payments.all(),
            many=True,
        )

        return Response(serializer.data)

# ==========================================================
# Payment ViewSet
# ==========================================================

class PaymentViewSet(viewsets.ModelViewSet):

    queryset = (
        Payment.objects
        .select_related(
            "invoice",
            "invoice__student",
            "payment_method",
            "received_by",
        )
        .prefetch_related(
            "receipt",
        )
    )

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "invoice",
        "payment_method",
        "status",
        "payment_date",
    ]

    search_fields = [
        "invoice__invoice_number",
        "invoice__student__first_name",
        "invoice__student__last_name",
        "reference_number",
    ]

    ordering_fields = [
        "payment_date",
        "amount",
        "created_at",
    ]

    ordering = [
        "-payment_date",
    ]

    def get_serializer_class(self):

        if self.action == "create":
            return PaymentCreateSerializer

        return PaymentSerializer

    def perform_create(self, serializer):

        payment = serializer.save(
            received_by=self.request.user
        )

        PaymentService.update_invoice(
            payment.invoice
        )

        BalanceService.recalculate(
            payment.invoice.student
        )

    @action(
        detail=False,
        methods=["get"],
        url_path="student/(?P<student_id>[^/.]+)",
    )
    def student_payments(self, request, student_id=None):

        queryset = self.get_queryset().filter(
            invoice__student_id=student_id
        )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(
        detail=True,
        methods=["get"],
    )
    def receipt(self, request, pk=None):

        payment = self.get_object()

        if not hasattr(payment, "receipt"):

            return Response(
                {
                    "detail": "Receipt not found."
                },
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = ReceiptSerializer(
            payment.receipt
        )

        return Response(serializer.data)

# ==========================================================
# Fine ViewSet
# ==========================================================

class FineViewSet(viewsets.ModelViewSet):

    queryset = (
        Fine.objects
        .select_related(
            "invoice",
            "invoice__student",
        )
    )

    serializer_class = FineSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "invoice",
        "created_at",
    ]

    search_fields = [
        "invoice__invoice_number",
        "invoice__student__first_name",
        "invoice__student__last_name",
        "reason",
    ]

    ordering_fields = [
        "amount",
        "created_at",
    ]

    ordering = [
        "-created_at",
    ]

# ==========================================================
# Receipt ViewSet
# ==========================================================

class ReceiptViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = (
        Receipt.objects
        .select_related(
            "payment",
            "payment__invoice",
            "payment__invoice__student",
            "issued_by",
        )
    )

    serializer_class = ReceiptSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "issued_date",
    ]

    search_fields = [
        "receipt_number",
        "payment__invoice__invoice_number",
        "payment__invoice__student__first_name",
        "payment__invoice__student__last_name",
    ]

    ordering_fields = [
        "issued_date",
    ]

    ordering = [
        "-issued_date",
    ]

    @action(
        detail=False,
        methods=["get"],
        url_path="student/(?P<student_id>[^/.]+)",
    )
    def student_receipts(
        self,
        request,
        student_id=None,
    ):

        queryset = self.get_queryset().filter(
            payment__invoice__student_id=student_id
        )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

# ==========================================================
# Invoice Item ViewSet
# ==========================================================

class InvoiceItemViewSet(viewsets.ModelViewSet):

    queryset = (
        InvoiceItem.objects
        .select_related(
            "invoice",
            "fee_category",
        )
    )

    serializer_class = InvoiceItemSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "invoice",
        "fee_category",
    ]

    search_fields = [
        "invoice__invoice_number",
        "fee_category__name",
        "description",
    ]

    ordering_fields = [
        "amount",
        "created_at",
    ]

    ordering = [
        "fee_category",
    ]

class FeeCategoryViewSet(viewsets.ModelViewSet):

    queryset = FeeCategory.objects.all()

    serializer_class = FeeCategorySerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "is_active",
        "is_mandatory",
    ]

    search_fields = [
        "name",
        "code",
        "description",
    ]

    ordering_fields = [
        "name",
        "created_at",
    ]

    ordering = [
        "name",
    ]

class PaymentMethodViewSet(viewsets.ModelViewSet):

    queryset = PaymentMethod.objects.all()

    serializer_class = PaymentMethodSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "is_active",
    ]

    search_fields = [
        "name",
        "code",
    ]

    ordering_fields = [
        "name",
    ]

    ordering = [
        "name",
    ]

class FeeStructureViewSet(viewsets.ModelViewSet):

    queryset = (
        FeeStructure.objects
        .select_related(
            "academic_year",
            "school_class",
            "fee_category",
        )
    )

    serializer_class = FeeStructureSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "academic_year",
        "school_class",
        "fee_category",
        "is_active",
    ]

    search_fields = [
        "academic_year__name",
        "school_class__name",
        "fee_category__name",
    ]

    ordering_fields = [
        "amount",
        "created_at",
    ]

    ordering = [
        "school_class",
    ]

# ==========================================================
# Student Balance ViewSet
# ==========================================================

class StudentBalanceViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = (
        StudentBalance.objects
        .select_related(
            "student",
        )
    )

    serializer_class = StudentBalanceSerializer

    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter,
    ]

    filterset_fields = [
        "student",
    ]

    search_fields = [
        "student__first_name",
        "student__last_name",
        "student__student_number",
    ]

    ordering_fields = [
        "outstanding_balance",
        "last_updated",
    ]

    ordering = [
        "-outstanding_balance",
    ]

    @action(
        detail=False,
        methods=["get"],
    )
    def dashboard(self, request):

        invoices = Invoice.objects.all()

        total_invoiced = (
            invoices.aggregate(
                total=Sum("total_amount")
            )["total"]
            or Decimal("0.00")
        )

        total_paid = (
            invoices.aggregate(
                total=Sum("amount_paid")
            )["total"]
            or Decimal("0.00")
        )

        total_outstanding = (
            invoices.aggregate(
                total=Sum("balance")
            )["total"]
            or Decimal("0.00")
        )

        total_students_with_balance = (
            StudentBalance.objects.filter(
                outstanding_balance__gt=0
            ).count()
        )

        total_paid_invoices = (
            Invoice.objects.filter(
                status="PAID"
            ).count()
        )

        total_pending_invoices = (
            Invoice.objects.filter(
                status="PARTIAL"
            ).count()
        )

        total_overdue_invoices = (
            Invoice.objects.filter(
                status="OVERDUE"
            ).count()
        )

        serializer = FinancialDashboardSerializer(
            {
                "total_invoiced": total_invoiced,
                "total_paid": total_paid,
                "total_outstanding": total_outstanding,
                "total_students_with_balance":
                    total_students_with_balance,
                "total_paid_invoices":
                    total_paid_invoices,
                "total_pending_invoices":
                    total_pending_invoices,
                "total_overdue_invoices":
                    total_overdue_invoices,
            }
        )

        return Response(serializer.data)

    @action(
        detail=False,
        methods=["get"],
    )
    def outstanding(self, request):

        queryset = (
            self.get_queryset()
            .filter(
                outstanding_balance__gt=0
            )
            .order_by(
                "-outstanding_balance"
            )
        )

        serializer = self.get_serializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(
        detail=True,
        methods=["post"],
    )
    def recalculate(self, request, pk=None):

        balance = self.get_object()

        BalanceService.recalculate(
            balance.student
        )

        balance.refresh_from_db()

        serializer = self.get_serializer(
            balance
        )

        return Response(serializer.data)
    
# ==========================================================
# Administrative Financial Operations
# ==========================================================

class FinancialAdministrationViewSet(viewsets.ViewSet):
    """
    Administrative financial operations.

    URL examples:
    /api/financial-administration/
    """

    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=["post"])
    def bulk_recalculate_balances(self, request):
        """
        Recalculate balances for every student.
        """

        updated = 0

        for balance in StudentBalance.objects.select_related("student"):
            BalanceService.recalculate(balance.student)
            updated += 1

        return Response(
            {
                "message": "Balances recalculated successfully.",
                "students_updated": updated,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["post"])
    def check_overdue_invoices(self, request):
        """
        Apply overdue fines where applicable.
        """

        invoices = Invoice.objects.filter(
            status__in=["ISSUED", "PARTIAL"]
        )

        processed = 0

        for invoice in invoices:
            FineService.apply_overdue_fine(invoice)
            processed += 1

        return Response(
            {
                "message": "Overdue invoices processed.",
                "processed": processed,
            },
            status=status.HTTP_200_OK,
        )

    @action(detail=False, methods=["get"])
    def revenue_summary(self, request):

        invoices = Invoice.objects.all()

        total_invoiced = (
            invoices.aggregate(
                total=Sum("total_amount")
            )["total"]
            or Decimal("0.00")
        )

        total_received = (
            Payment.objects.aggregate(
                total=Sum("amount")
            )["total"]
            or Decimal("0.00")
        )

        outstanding = (
            invoices.aggregate(
                total=Sum("balance")
            )["total"]
            or Decimal("0.00")
        )

        return Response(
            {
                "total_invoiced": total_invoiced,
                "total_received": total_received,
                "outstanding_balance": outstanding,
            }
        )

    @action(detail=False, methods=["get"])
    def payment_summary(self, request):

        return Response(
            {
                "payments_today":
                    Payment.objects.filter(
                        payment_date=date.today()
                    ).count(),

                "completed_payments":
                    Payment.objects.filter(
                        status="COMPLETED"
                    ).count(),

                "failed_payments":
                    Payment.objects.filter(
                        status="FAILED"
                    ).count(),

                "refunded_payments":
                    Payment.objects.filter(
                        status="REFUNDED"
                    ).count(),
            }
        )

    @action(detail=False, methods=["get"])
    def outstanding_students(self, request):

        queryset = StudentBalance.objects.filter(
            outstanding_balance__gt=0
        ).order_by(
            "-outstanding_balance"
        )

        serializer = StudentBalanceSerializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def overdue_invoices(self, request):

        queryset = Invoice.objects.filter(
            status="OVERDUE"
        )

        serializer = InvoiceSerializer(
            queryset,
            many=True,
        )

        return Response(serializer.data)