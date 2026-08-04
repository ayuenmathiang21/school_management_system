import uuid
from decimal import Decimal
from django.db.models import Sum
from django.db import models
from django.core.validators import MinValueValidator
from django.conf import settings

from students.models import Student
from academics.models import (
    AcademicYear,
    SchoolClass,
)

# ==========================================================
# Fee Category
# ==========================================================

class FeeCategory(models.Model):
    """
    Defines the different types of fees charged by the school.
    Example:
        - Tuition
        - Library
        - Laboratory
        - Examination
        - Sports
        - Transport
    """

    fee_category_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    code = models.CharField(
        max_length=20,
        unique=True,
    )

    description = models.TextField(
        blank=True,
    )

    is_mandatory = models.BooleanField(
        default=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Fee Category"
        verbose_name_plural = "Fee Categories"

    def __str__(self):
        return self.name


# ==========================================================
# Payment Method
# ==========================================================

class PaymentMethod(models.Model):
    """
    Defines supported payment methods.
    """

    payment_method_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    name = models.CharField(
        max_length=100,
        unique=True,
    )

    code = models.CharField(
        max_length=20,
        unique=True,
    )

    description = models.TextField(
        blank=True,
    )

    requires_reference = models.BooleanField(
        default=False,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "Payment Method"
        verbose_name_plural = "Payment Methods"

    def __str__(self):
        return self.name


# ==========================================================
# Fee Structure
# ==========================================================

class FeeStructure(models.Model):
    """
    Defines fee amounts for each class and academic year.
    """

    fee_structure_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    academic_year = models.ForeignKey(
        AcademicYear,
        on_delete=models.CASCADE,
        related_name="fee_structures",
    )

    school_class = models.ForeignKey(
        SchoolClass,
        on_delete=models.CASCADE,
        related_name="fee_structures",
    )

    fee_category = models.ForeignKey(
        FeeCategory,
        on_delete=models.CASCADE,
        related_name="fee_structures",
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    due_days = models.PositiveIntegerField(
        default=30,
        help_text="Number of days after invoice generation before payment is due.",
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "academic_year",
            "school_class",
            "fee_category",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "academic_year",
                    "school_class",
                    "fee_category",
                ],
                name="unique_fee_structure",
            )
        ]

    def __str__(self):
        return (
            f"{self.academic_year} | "
            f"{self.school_class} | "
            f"{self.fee_category}"
        )
# ==========================================================
# Discount
# ==========================================================

class Discount(models.Model):
    """
    Discounts applied to individual students.
    Example:
        - Staff Child Discount
        - Sibling Discount
        - Merit Discount
    """

    DISCOUNT_TYPE_CHOICES = [
        ("PERCENTAGE", "Percentage"),
        ("FIXED", "Fixed Amount"),
    ]

    discount_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="discounts",
    )

    name = models.CharField(
        max_length=100,
    )

    discount_type = models.CharField(
        max_length=20,
        choices=DISCOUNT_TYPE_CHOICES,
        default="PERCENTAGE",
    )

    value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    reason = models.TextField(
        blank=True,
    )

    start_date = models.DateField()

    end_date = models.DateField(
        null=True,
        blank=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_discounts",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "student",
            "name",
        ]

    def __str__(self):
        return f"{self.student} - {self.name}"


# ==========================================================
# Scholarship
# ==========================================================

class Scholarship(models.Model):
    """
    Scholarships awarded to students.
    """

    scholarship_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="scholarships",
    )

    name = models.CharField(
        max_length=150,
    )

    sponsor = models.CharField(
        max_length=150,
        blank=True,
    )

    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    description = models.TextField(
        blank=True,
    )

    start_date = models.DateField()

    end_date = models.DateField(
        null=True,
        blank=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "student",
            "name",
        ]

    def __str__(self):
        return f"{self.student} - {self.name}"


# ==========================================================
# Fee Waiver
# ==========================================================

class FeeWaiver(models.Model):
    """
    Approved fee waiver for a student.
    """

    waiver_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="fee_waivers",
    )

    fee_category = models.ForeignKey(
        FeeCategory,
        on_delete=models.CASCADE,
        related_name="fee_waivers",
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    reason = models.TextField()

    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="approved_fee_waivers",
    )

    approval_date = models.DateField(
        auto_now_add=True,
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "student",
            "fee_category",
        ]

    def __str__(self):
        return (
            f"{self.student} - "
            f"{self.fee_category}"
        )
# ==========================================================
# Student Fee
# ==========================================================

class StudentFee(models.Model):
    """
    Assigns a fee structure to a student.
    """

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("ACTIVE", "Active"),
        ("COMPLETED", "Completed"),
        ("CANCELLED", "Cancelled"),
    ]

    student_fee_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="student_fees",
    )

    fee_structure = models.ForeignKey(
        FeeStructure,
        on_delete=models.CASCADE,
        related_name="student_fees",
    )

    assigned_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    assigned_date = models.DateField(
        auto_now_add=True,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="ACTIVE",
    )

    remarks = models.TextField(
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="assigned_student_fees",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "student",
            "fee_structure",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "student",
                    "fee_structure",
                ],
                name="unique_student_fee",
            )
        ]

    def __str__(self):
        return (
            f"{self.student} - "
            f"{self.fee_structure.fee_category}"
        )


# ==========================================================
# Invoice
# ==========================================================

class Invoice(models.Model):
    """
    Student fee invoice.
    """

    STATUS_CHOICES = [
        ("DRAFT", "Draft"),
        ("ISSUED", "Issued"),
        ("PARTIAL", "Partially Paid"),
        ("PAID", "Paid"),
        ("OVERDUE", "Overdue"),
        ("CANCELLED", "Cancelled"),
    ]

    invoice_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    invoice_number = models.CharField(
        max_length=50,
        unique=True,
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="invoices",
    )

    issue_date = models.DateField(
        auto_now_add=True,
    )

    due_date = models.DateField()

    total_amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    amount_paid = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="ISSUED",
    )

    notes = models.TextField(
        blank=True,
    )

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_invoices",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "-issue_date",
            "invoice_number",
        ]

    def __str__(self):
        return self.invoice_number


# ==========================================================
# Invoice Item
# ==========================================================

class InvoiceItem(models.Model):
    """
    Individual fee item within an invoice.
    """

    invoice_item_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="items",
    )

    fee_category = models.ForeignKey(
        FeeCategory,
        on_delete=models.PROTECT,
        related_name="invoice_items",
    )

    description = models.CharField(
        max_length=255,
        blank=True,
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = [
            "fee_category",
        ]

    def __str__(self):
        return (
            f"{self.invoice.invoice_number} - "
            f"{self.fee_category.name}"
        )

# ==========================================================
# Payment
# ==========================================================

class Payment(models.Model):
    """
    Records payments made against invoices.
    """

    STATUS_CHOICES = [
        ("PENDING", "Pending"),
        ("COMPLETED", "Completed"),
        ("FAILED", "Failed"),
        ("REFUNDED", "Refunded"),
    ]

    payment_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="payments",
    )

    payment_method = models.ForeignKey(
        PaymentMethod,
        on_delete=models.PROTECT,
        related_name="payments",
    )

    payment_date = models.DateField(
        auto_now_add=True,
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    reference_number = models.CharField(
        max_length=100,
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="COMPLETED",
    )

    remarks = models.TextField(
        blank=True,
    )

    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="received_payments",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "-payment_date",
            "-created_at",
        ]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

        total_paid = (
            self.invoice.payments.aggregate(
                total=Sum("amount")
            )["total"]
            or Decimal("0.00")
        )

        self.invoice.amount_paid = total_paid
        self.invoice.balance = (
            self.invoice.total_amount - total_paid
        )

        if self.invoice.balance <= Decimal("0.00"):
            self.invoice.status = "PAID"
        elif total_paid > Decimal("0.00"):
            self.invoice.status = "PARTIAL"
        else:
            self.invoice.status = "ISSUED"

        self.invoice.save()

    def __str__(self):
        return (
            f"{self.invoice.invoice_number} - "
            f"{self.amount}"
        )


# ==========================================================
# Receipt
# ==========================================================

class Receipt(models.Model):
    """
    Payment receipt.
    """

    receipt_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    receipt_number = models.CharField(
        max_length=50,
        unique=True,
    )

    payment = models.OneToOneField(
        Payment,
        on_delete=models.CASCADE,
        related_name="receipt",
    )

    issued_date = models.DateField(
        auto_now_add=True,
    )

    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="issued_receipts",
    )

    class Meta:
        ordering = [
            "-issued_date",
        ]

    def __str__(self):
        return self.receipt_number


# ==========================================================
# Fine
# ==========================================================

class Fine(models.Model):
    """
    Late payment penalties.
    """

    fine_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.CASCADE,
        related_name="fines",
    )

    reason = models.CharField(
        max_length=255,
    )

    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = [
            "-created_at",
        ]

    def __str__(self):
        return (
            f"{self.invoice.invoice_number} - "
            f"{self.amount}"
        )


# ==========================================================
# Student Balance
# ==========================================================

class StudentBalance(models.Model):
    """
    Stores the current outstanding balance for each student.
    """

    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        related_name="balance",
    )

    total_invoiced = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    total_paid = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    outstanding_balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
    )

    last_updated = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = [
            "student",
        ]

    def update_balance(self):
        invoices = Invoice.objects.filter(student=self.student)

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

        self.total_invoiced = total_invoiced
        self.total_paid = total_paid
        self.outstanding_balance = (
            total_invoiced - total_paid
        )

        self.save(update_fields=[
            "total_invoiced",
            "total_paid",
            "outstanding_balance",
            "last_updated",
        ])

    def __str__(self):
        return (
            f"{self.student} - "
            f"{self.outstanding_balance}"
        )