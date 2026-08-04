from rest_framework import serializers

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


# ==========================================================
# Fee Category Serializer
# ==========================================================

class FeeCategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = FeeCategory
        fields = "__all__"
        read_only_fields = (
            "fee_category_id",
            "created_at",
            "updated_at",
        )


# ==========================================================
# Payment Method Serializer
# ==========================================================

class PaymentMethodSerializer(serializers.ModelSerializer):

    class Meta:
        model = PaymentMethod
        fields = "__all__"
        read_only_fields = (
            "payment_method_id",
            "created_at",
            "updated_at",
        )


# ==========================================================
# Fee Structure Serializer
# ==========================================================

class FeeStructureSerializer(serializers.ModelSerializer):

    academic_year_name = serializers.CharField(
        source="academic_year.name",
        read_only=True,
    )

    class_name = serializers.CharField(
        source="school_class.name",
        read_only=True,
    )

    fee_category_name = serializers.CharField(
        source="fee_category.name",
        read_only=True,
    )

    class Meta:
        model = FeeStructure
        fields = (
            "fee_structure_id",
            "academic_year",
            "academic_year_name",
            "school_class",
            "class_name",
            "fee_category",
            "fee_category_name",
            "amount",
            "due_days",
            "is_active",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "fee_structure_id",
            "created_at",
            "updated_at",
        )


# ==========================================================
# Discount Serializer
# ==========================================================

class DiscountSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.full_name",
        read_only=True,
    )

    class Meta:
        model = Discount
        fields = "__all__"
        read_only_fields = (
            "discount_id",
            "created_at",
            "updated_at",
        )


# ==========================================================
# Scholarship Serializer
# ==========================================================

class ScholarshipSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.full_name",
        read_only=True,
    )

    class Meta:
        model = Scholarship
        fields = "__all__"
        read_only_fields = (
            "scholarship_id",
            "created_at",
            "updated_at",
        )


# ==========================================================
# Fee Waiver Serializer
# ==========================================================

class FeeWaiverSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.full_name",
        read_only=True,
    )

    fee_category_name = serializers.CharField(
        source="fee_category.name",
        read_only=True,
    )

    approved_by_name = serializers.CharField(
        source="approved_by.username",
        read_only=True,
    )

    class Meta:
        model = FeeWaiver
        fields = "__all__"
        read_only_fields = (
            "waiver_id",
            "approval_date",
            "created_at",
            "updated_at",
        )

# ==========================================================
# Student Fee Serializer
# ==========================================================

class StudentFeeSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.full_name",
        read_only=True,
    )

    fee_category = serializers.CharField(
        source="fee_structure.fee_category.name",
        read_only=True,
    )

    academic_year = serializers.CharField(
        source="fee_structure.academic_year.name",
        read_only=True,
    )

    school_class = serializers.CharField(
        source="fee_structure.school_class.name",
        read_only=True,
    )

    class Meta:
        model = StudentFee
        fields = (
            "student_fee_id",
            "student",
            "student_name",
            "fee_structure",
            "fee_category",
            "academic_year",
            "school_class",
            "assigned_amount",
            "assigned_date",
            "status",
            "remarks",
            "created_by",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "student_fee_id",
            "assigned_date",
            "created_at",
            "updated_at",
        )


# ==========================================================
# Invoice Item Serializer
# ==========================================================

class InvoiceItemSerializer(serializers.ModelSerializer):

    fee_category_name = serializers.CharField(
        source="fee_category.name",
        read_only=True,
    )

    class Meta:
        model = InvoiceItem
        fields = (
            "invoice_item_id",
            "invoice",
            "fee_category",
            "fee_category_name",
            "description",
            "amount",
            "created_at",
        )

        read_only_fields = (
            "invoice_item_id",
            "created_at",
        )


# ==========================================================
# Invoice Serializer
# ==========================================================

class InvoiceSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.full_name",
        read_only=True,
    )

    items = InvoiceItemSerializer(
        many=True,
        read_only=True,
    )

    total_items = serializers.SerializerMethodField()

    class Meta:
        model = Invoice
        fields = (
            "invoice_id",
            "invoice_number",
            "student",
            "student_name",
            "issue_date",
            "due_date",
            "total_amount",
            "amount_paid",
            "balance",
            "status",
            "notes",
            "created_by",
            "created_at",
            "updated_at",
            "total_items",
            "items",
        )

        read_only_fields = (
            "invoice_id",
            "invoice_number",
            "issue_date",
            "amount_paid",
            "balance",
            "created_at",
            "updated_at",
        )

    def get_total_items(self, obj):
        return obj.items.count()

# ==========================================================
# Payment Serializer
# ==========================================================

class PaymentSerializer(serializers.ModelSerializer):

    invoice_number = serializers.CharField(
        source="invoice.invoice_number",
        read_only=True,
    )

    student_name = serializers.CharField(
        source="invoice.student.full_name",
        read_only=True,
    )

    payment_method_name = serializers.CharField(
        source="payment_method.name",
        read_only=True,
    )

    received_by_name = serializers.CharField(
        source="received_by.username",
        read_only=True,
    )

    receipt_number = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = (
            "payment_id",
            "invoice",
            "invoice_number",
            "student_name",
            "payment_method",
            "payment_method_name",
            "payment_date",
            "amount",
            "reference_number",
            "status",
            "remarks",
            "received_by",
            "received_by_name",
            "receipt_number",
            "created_at",
            "updated_at",
        )

        read_only_fields = (
            "payment_id",
            "payment_date",
            "created_at",
            "updated_at",
        )

    def get_receipt_number(self, obj):
        if hasattr(obj, "receipt"):
            return obj.receipt.receipt_number
        return None


# ==========================================================
# Receipt Serializer
# ==========================================================

class ReceiptSerializer(serializers.ModelSerializer):

    invoice_number = serializers.CharField(
        source="payment.invoice.invoice_number",
        read_only=True,
    )

    student_name = serializers.CharField(
        source="payment.invoice.student.full_name",
        read_only=True,
    )

    payment_amount = serializers.DecimalField(
        source="payment.amount",
        max_digits=12,
        decimal_places=2,
        read_only=True,
    )

    payment_method = serializers.CharField(
        source="payment.payment_method.name",
        read_only=True,
    )

    issued_by_name = serializers.CharField(
        source="issued_by.username",
        read_only=True,
    )

    class Meta:
        model = Receipt
        fields = (
            "receipt_id",
            "receipt_number",
            "payment",
            "invoice_number",
            "student_name",
            "payment_amount",
            "payment_method",
            "issued_date",
            "issued_by",
            "issued_by_name",
        )

        read_only_fields = (
            "receipt_id",
            "receipt_number",
            "issued_date",
        )


# ==========================================================
# Fine Serializer
# ==========================================================

class FineSerializer(serializers.ModelSerializer):

    invoice_number = serializers.CharField(
        source="invoice.invoice_number",
        read_only=True,
    )

    student_name = serializers.CharField(
        source="invoice.student.full_name",
        read_only=True,
    )

    class Meta:
        model = Fine
        fields = (
            "fine_id",
            "invoice",
            "invoice_number",
            "student_name",
            "reason",
            "amount",
            "created_at",
        )

        read_only_fields = (
            "fine_id",
            "created_at",
        )


# ==========================================================
# Student Balance Serializer
# ==========================================================

class StudentBalanceSerializer(serializers.ModelSerializer):

    student_name = serializers.CharField(
        source="student.full_name",
        read_only=True,
    )

    total_due = serializers.SerializerMethodField()

    class Meta:
        model = StudentBalance
        fields = (
            "student",
            "student_name",
            "total_invoiced",
            "total_paid",
            "outstanding_balance",
            "total_due",
            "last_updated",
        )

        read_only_fields = (
            "total_invoiced",
            "total_paid",
            "outstanding_balance",
            "last_updated",
        )

    def get_total_due(self, obj):
        return obj.outstanding_balance

from django.db import transaction

# ==========================================================
# Invoice Creation Serializer
# ==========================================================

class InvoiceCreateSerializer(serializers.ModelSerializer):
    """
    Creates an invoice together with its invoice items.
    """

    items = InvoiceItemSerializer(
        many=True,
        write_only=True,
    )

    class Meta:
        model = Invoice
        fields = (
            "student",
            "due_date",
            "notes",
            "items",
        )

    @transaction.atomic
    def create(self, validated_data):

        items_data = validated_data.pop("items")

        request = self.context.get("request")

        invoice = Invoice.objects.create(
            **validated_data,
            created_by=request.user if request else None,
        )

        total = 0

        for item in items_data:

            invoice_item = InvoiceItem.objects.create(
                invoice=invoice,
                **item,
            )

            total += invoice_item.amount

        invoice.total_amount = total
        invoice.balance = total
        invoice.save()

        return invoice
# ==========================================================
# Payment Create Serializer
# ==========================================================

class PaymentCreateSerializer(serializers.ModelSerializer):
    """
    Creates a payment record and updates invoice payment information.
    """

    class Meta:
        model = Payment
        fields = (
            "invoice",
            "payment_method",
            "amount",
            "reference_number",
            "status",
            "remarks",
        )

    @transaction.atomic
    def create(self, validated_data):

        payment = Payment.objects.create(
            **validated_data,
            received_by=self.context["request"].user
            if self.context.get("request")
            else None,
        )

        invoice = payment.invoice

        invoice.amount_paid += payment.amount
        invoice.balance = (
            invoice.total_amount - invoice.amount_paid
        )

        if invoice.balance <= 0:
            invoice.status = "PAID"

        invoice.save()

        return payment

# ==========================================================
# Financial Dashboard Serializer
# ==========================================================

class FinancialDashboardSerializer(serializers.Serializer):
    """
    Serializer for financial summary dashboard.
    """

    total_fee_expected = serializers.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    total_collected = serializers.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    total_pending = serializers.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    total_students = serializers.IntegerField()

    paid_invoices = serializers.IntegerField()

    pending_invoices = serializers.IntegerField()