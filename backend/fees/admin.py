from django.contrib import admin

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

@admin.register(FeeCategory)
class FeeCategoryAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "code",
        "is_mandatory",
        "is_active",
        "created_at",
    )

    search_fields = (
        "name",
        "code",
    )

    list_filter = (
        "is_active",
        "is_mandatory",
    )

    ordering = (
        "name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


# ==========================================================
# Payment Method
# ==========================================================

@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):

    list_display = (
        "payment_method_id",
        "name",
        "is_active",
    )

    search_fields = (
        "name",
    )

    list_filter = (
        "is_active",
    )

    ordering = (
        "name",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

@admin.register(FeeStructure)
class FeeStructureAdmin(admin.ModelAdmin):

    list_display = (
        "fee_category",
        "academic_year",
        "school_class",
        "amount",
        "due_days",
        "is_active",
    )

    search_fields = (
        "fee_category__name",
        "academic_year__name",
        "school_class__name",
    )

    list_filter = (
        "academic_year",
        "school_class",
        "fee_category",
        "is_active",
    )

    autocomplete_fields = (
        "academic_year",
        "school_class",
        "fee_category",
    )

    ordering = (
        "academic_year",
        "school_class",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

@admin.register(Discount)
class DiscountAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "name",
        "discount_type",
        "value",
        "is_active",
    )

    search_fields = (
        "student__first_name",
        "student__last_name",
        "name",
    )

    list_filter = (
        "discount_type",
        "is_active",
    )

    autocomplete_fields = (
        "student",
        "created_by",
    )

    ordering = (
        "student",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

@admin.register(Scholarship)
class ScholarshipAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "name",
        "sponsor",
        "percentage",
        "is_active",
    )

    search_fields = (
        "student__first_name",
        "student__last_name",
        "name",
        "sponsor",
    )

    list_filter = (
        "is_active",
    )

    autocomplete_fields = (
        "student",
    )

    ordering = (
        "student",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )

@admin.register(FeeWaiver)
class FeeWaiverAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "fee_category",
        "amount",
        "approval_date",
        "is_active",
    )

    search_fields = (
        "student__first_name",
        "student__last_name",
    )

    list_filter = (
        "fee_category",
        "is_active",
    )

    autocomplete_fields = (
        "student",
        "fee_category",
        "approved_by",
    )

    ordering = (
        "-approval_date",
    )

    readonly_fields = (
        "approval_date",
        "created_at",
        "updated_at",
    )

from .services import (
    BalanceService,
    FineService,
)

# ==========================================================
# Student Fee
# ==========================================================

@admin.register(StudentFee)
class StudentFeeAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "fee_structure",
        "assigned_amount",
        "status",
        "assigned_date",
    )

    search_fields = (
        "student__first_name",
        "student__last_name",
        "fee_structure__fee_category__name",
    )

    list_filter = (
        "status",
        "assigned_date",
    )

    autocomplete_fields = (
        "student",
        "fee_structure",
        "created_by",
    )

    ordering = (
        "-assigned_date",
    )

    readonly_fields = (
        "assigned_date",
        "created_at",
        "updated_at",
    )


# ==========================================================
# Invoice Item
# ==========================================================

class InvoiceItemInline(admin.TabularInline):

    model = InvoiceItem

    extra = 0

    autocomplete_fields = (
        "fee_category",
    )


# ==========================================================
# Invoice
# ==========================================================

@admin.action(description="Mark selected invoices as Paid")
def mark_paid(modeladmin, request, queryset):

    queryset.update(
        status="PAID",
        balance=0,
    )


@admin.action(description="Apply overdue fine")
def apply_overdue(modeladmin, request, queryset):

    for invoice in queryset:
        FineService.apply_overdue_fine(invoice)


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):

    list_display = (
        "invoice_number",
        "student",
        "issue_date",
        "due_date",
        "total_amount",
        "amount_paid",
        "balance",
        "status",
    )

    search_fields = (
        "invoice_number",
        "student__first_name",
        "student__last_name",
    )

    list_filter = (
        "status",
        "issue_date",
        "due_date",
    )

    autocomplete_fields = (
        "student",
        "created_by",
    )

    readonly_fields = (
        "invoice_number",
        "created_at",
        "updated_at",
    )

    ordering = (
        "-issue_date",
    )

    inlines = [
        InvoiceItemInline,
    ]

    actions = [
        mark_paid,
        apply_overdue,
    ]


# ==========================================================
# Invoice Item
# ==========================================================

@admin.register(InvoiceItem)
class InvoiceItemAdmin(admin.ModelAdmin):

    list_display = (
        "invoice",
        "fee_category",
        "amount",
    )

    search_fields = (
        "invoice__invoice_number",
        "fee_category__name",
    )

    autocomplete_fields = (
        "invoice",
        "fee_category",
    )


# ==========================================================
# Payment
# ==========================================================

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):

    list_display = (
        "invoice",
        "payment_method",
        "amount",
        "payment_date",
        "status",
    )

    search_fields = (
        "invoice__invoice_number",
        "reference_number",
    )

    list_filter = (
        "payment_method",
        "status",
        "payment_date",
    )

    autocomplete_fields = (
        "invoice",
        "payment_method",
        "received_by",
    )

    ordering = (
        "-payment_date",
    )

    readonly_fields = (
        "payment_date",
        "created_at",
        "updated_at",
    )


# ==========================================================
# Receipt
# ==========================================================

@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):

    list_display = (
        "receipt_number",
        "payment",
        "issued_date",
    )

    search_fields = (
        "receipt_number",
        "payment__invoice__invoice_number",
    )

    autocomplete_fields = (
        "payment",
        "issued_by",
    )

    readonly_fields = (
        "receipt_number",
        "issued_date",
    )


# ==========================================================
# Fine
# ==========================================================

@admin.register(Fine)
class FineAdmin(admin.ModelAdmin):

    list_display = (
        "invoice",
        "reason",
        "amount",
        "created_at",
    )

    search_fields = (
        "invoice__invoice_number",
        "reason",
    )

    autocomplete_fields = (
        "invoice",
    )

    readonly_fields = (
        "created_at",
    )


# ==========================================================
# Student Balance
# ==========================================================

@admin.action(description="Recalculate selected balances")
def recalculate_balances(modeladmin, request, queryset):

    for balance in queryset:
        BalanceService.recalculate(balance.student)


@admin.register(StudentBalance)
class StudentBalanceAdmin(admin.ModelAdmin):

    list_display = (
        "student",
        "total_invoiced",
        "total_paid",
        "outstanding_balance",
        "last_updated",
    )

    search_fields = (
        "student__first_name",
        "student__last_name",
    )

    readonly_fields = (
        "total_invoiced",
        "total_paid",
        "outstanding_balance",
        "last_updated",
    )

    actions = [
        recalculate_balances,
    ]