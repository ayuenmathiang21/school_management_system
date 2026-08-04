from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Payment
from .services import (
    PaymentService,
    ReceiptService,
)


@receiver(post_save, sender=Payment)
def payment_created(sender, instance, created, **kwargs):

    if not created:
        return

    PaymentService.update_invoice(
        instance.invoice
    )

    if not hasattr(instance, "receipt"):
        ReceiptService.create_receipt(
            payment=instance,
            user=instance.received_by,
        )