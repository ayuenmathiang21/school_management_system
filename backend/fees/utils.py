import uuid
from django.utils import timezone


def generate_invoice_number():
    """
    Example:
    INV-2026-000001
    """

    year = timezone.now().year

    unique = str(uuid.uuid4().int)[:6]

    return f"INV-{year}-{unique}"


def generate_receipt_number():
    """
    Example:
    RCP-2026-000001
    """

    year = timezone.now().year

    unique = str(uuid.uuid4().int)[:6]

    return f"RCP-{year}-{unique}"