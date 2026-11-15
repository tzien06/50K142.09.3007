from django.db import transaction
from .models import IdentifierSequence


def next_code(namespace, prefix, digits, model):
    """Allocate identifiers while locking the namespace; skip imported codes."""
    with transaction.atomic():
        IdentifierSequence.objects.get_or_create(namespace=namespace)
        sequence = IdentifierSequence.objects.select_for_update().get(pk=namespace)
        while True:
            sequence.value += 1
            if sequence.value >= 10**digits:
                raise ValueError("Đã hết mã khả dụng")
            code = f"{prefix}{sequence.value:0{digits}d}"
            if not model.objects.filter(pk=code).exists():
                sequence.save(update_fields=["value"])
                return code


def price_history_code():
    from catalog.models import PriceHistory

    return next_code("price-history", "", 6, PriceHistory)


def stock_history_code():
    from inventory.models import StockHistory

    return next_code("stock-history", "", 6, StockHistory)


def order_item_code():
    from orders.models import OrderItem

    return next_code("order-item", "CT", 8, OrderItem)
