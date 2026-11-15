import unicodedata
from django.core.paginator import Paginator
from django.db.models import Q
from decimal import Decimal
from django.db.models import Count, Sum, Q
from django.http import Http404
from accounts.models import Role
from orders.models import Order
from .models import Customer


def customer_data(code, user):
    fields = ["code", "name", "address", "note", "group_id", "group__name"]
    if user.role_id == Role.OWNER:
        fields.append("phone")
    row = Customer.objects.filter(pk=code).values(*fields).first()
    if row is None:
        raise Http404
    if user.role_id == Role.OWNER:
        totals = (
            Order.objects.filter(customer_id=code)
            .exclude(status="Đã xóa")
            .aggregate(
                total_orders=Count("code"),
                total_revenue=Sum("total", filter=Q(status="Đã hoàn tất")),
            )
        )
        row["total_orders"] = totals["total_orders"]
        row["total_revenue"] = totals["total_revenue"] or Decimal(0)
    return row


def customer_page(query, group, owner, page_number):
    rows = Customer.objects.all()
    if query:
        condition = Q(name_key__contains=unicodedata.normalize("NFC", query).casefold())
        if owner:
            condition |= Q(phone__contains=query)
        rows = rows.filter(condition)
    if group:
        rows = rows.filter(group_id=group)
    fields = ["code", "name", "group__name"]
    if owner:
        fields.append("phone")
    page = Paginator(
        rows.order_by("name_key", "code").values(*fields), 3 if owner else 4
    ).get_page(page_number)
    return page
