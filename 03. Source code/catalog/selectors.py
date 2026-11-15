"""Read-only catalog projections; no request or write operations."""
import unicodedata
from django.core.paginator import Paginator
from .models import Product
from orders.models import OrderItem
from .constants import ACTIVE


def product_page(query, page_number):
    products = Product.objects.filter(status=ACTIVE)
    if query:
        products = products.filter(
            name_key__contains=unicodedata.normalize("NFC", query).casefold()
        )
    page = Paginator(
        products.order_by("-created_at", "code").values("code", "name"), 4
    ).get_page(page_number)
    return page


def product_data(code, owner):
    fields = [
        "code",
        "name",
        "unit",
        "retail_price",
        "wholesale_price",
        "loyal_retail_price",
        "loyal_wholesale_price",
        "wholesale_threshold",
        "status",
    ]
    if owner:
        fields.append("cost_price")
    product = (
        Product.objects.filter(pk=code, status=ACTIVE)
        .values(*fields)
        .first()
    )
    return product


def in_processing_order(code):
    return OrderItem.objects.filter(product_id=code, order__status='Đang xử lý').exists()
