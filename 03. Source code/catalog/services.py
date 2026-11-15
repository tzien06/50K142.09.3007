from django.db import transaction
from django.http import Http404
from django.utils import timezone
from core.models import AuditLog, Draft
from inventory.models import Stock
from orders.models import OrderItem
from .constants import ACTIVE, ADD_FIELDS, EDIT_FIELDS, PRICE_FIELDS
from .models import Product, PriceHistory



class ProductInProcessingOrder(Exception):
    pass


def locked_product(code):
    try:
        return Product.objects.select_for_update().get(pk=code, status=ACTIVE)
    except Product.DoesNotExist as error:
        raise Http404 from error


@transaction.atomic
def create_product(code, data, actor):
    product = Product(code=code, **{name: data[name] for name in ADD_FIELDS})
    product.full_clean()
    product.save(force_insert=True)
    Stock.objects.create(
        code=code, product=product, quantity=0, minimum=0, last_received=0
    )
    Draft.objects.filter(user=actor, form_key="products").delete()
    return product


@transaction.atomic
def update_product(code, data, actor):
    product = locked_product(code)
    changes = {
        key: {"old": getattr(product, key), "new": data[key]}
        for key in EDIT_FIELDS
        if getattr(product, key) != data[key]
    }
    if not changes:
        return False
    for key, values in changes.items():
        setattr(product, key, values["new"])
    product.full_clean()
    product.save()
    for key, values in changes.items():
        if key == "name" or key in PRICE_FIELDS:
            PriceHistory.objects.create(
                product=product,
                actor=actor,
                change=key,
                old_value=str(values["old"]),
                new_value=str(values["new"]),
            )
    AuditLog.objects.create(
        actor=actor,
        action="product_update",
        target=code,
        details={
            key: {kind: str(value) for kind, value in values.items()}
            for key, values in changes.items()
        },
    )
    Draft.objects.filter(user=actor, form_key=f"product-edit-{code}").delete()
    return True


@transaction.atomic
def delete_product(code):
    product = locked_product(code)
    if OrderItem.objects.filter(product=product, order__status="Đang xử lý").exists():
        raise ProductInProcessingOrder
    product.status = "Ngừng kinh doanh"
    product.deleted_at = timezone.now()
    product.save(update_fields=["status", "deleted_at", "updated_at"])
