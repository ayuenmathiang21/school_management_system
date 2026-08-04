from decimal import Decimal
from django.db.models import Sum
from django.utils import timezone

from .models import (
    Invoice,
    Receipt,
    StudentBalance,
    Fine,
)

from .utils import (
    generate_invoice_number,
    generate_receipt_number,
)

class InvoiceService:

    @staticmethod
    def create_invoice(student, due_date):

        invoice = Invoice.objects.create(
            student=student,
            invoice_number=generate_invoice_number(),
            due_date=due_date,
        )

        return invoice

class ReceiptService:

    @staticmethod
    def create_receipt(payment, user):

        return Receipt.objects.create(
            payment=payment,
            receipt_number=generate_receipt_number(),
            issued_by=user,
        )

class BalanceService:

    @staticmethod
    def recalculate(student):

        invoices = Invoice.objects.filter(
            student=student
        )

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

        balance, _ = StudentBalance.objects.get_or_create(
            student=student
        )

        balance.total_invoiced = total_invoiced
        balance.total_paid = total_paid
        balance.outstanding_balance = (
            total_invoiced - total_paid
        )

        balance.save()

        return balance

class PaymentService:

    @staticmethod
    def update_invoice(invoice):

        total_paid = (
            invoice.payments.aggregate(
                total=Sum("amount")
            )["total"]
            or Decimal("0.00")
        )

        invoice.amount_paid = total_paid

        invoice.balance = (
            invoice.total_amount
            - total_paid
        )

        if invoice.balance <= 0:
            invoice.status = "PAID"

        elif total_paid > 0:
            invoice.status = "PARTIAL"

        else:
            invoice.status = "ISSUED"

        invoice.save()

        BalanceService.recalculate(
            invoice.student
        )

class FineService:

    @staticmethod
    def apply_overdue_fine(invoice):

        if invoice.status == "PAID":
            return

        today = timezone.now().date()

        if today <= invoice.due_date:
            return

        if Fine.objects.filter(
            invoice=invoice
        ).exists():
            return

        Fine.objects.create(
            invoice=invoice,
            reason="Late payment",
            amount=Decimal("10.00"),
        )

        invoice.total_amount += Decimal("10.00")
        invoice.balance += Decimal("10.00")
        invoice.status = "OVERDUE"

        invoice.save()

