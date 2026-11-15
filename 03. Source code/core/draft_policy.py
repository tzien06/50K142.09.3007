"""Draft access policy independent of menu presentation."""
from django.core.exceptions import PermissionDenied
from django.http import Http404
from accounts.models import Role
from .drafts import allowed_fields


DRAFT_ROLES = {
    'products': (Role.OWNER, Role.SALES),
    'accounts': (Role.OWNER,), 'reports': (Role.OWNER,),
    'customers': (Role.OWNER, Role.SALES), 'stock': (Role.OWNER, Role.SALES),
    'orders': (Role.OWNER, Role.SALES), 'inventory': (Role.OWNER, Role.WAREHOUSE),
    'customer-add': (Role.OWNER, Role.SALES),
    'customer-search': (Role.OWNER, Role.SALES), 'customer-edit': (Role.OWNER, Role.SALES),
}


def authorize_draft(user, form_key):
    product_edit = form_key.startswith("product-edit-")
    customer_edit = form_key.startswith("customer-edit-")
    inventory_edit = form_key.startswith("inventory-update-")
    order_edit = form_key.startswith("order-edit-")
    key = ('customer-edit' if customer_edit else 'inventory' if inventory_edit
           else 'orders' if order_edit else 'products' if product_edit else form_key)
    entry = DRAFT_ROLES.get(key)
    if entry is None:
        raise Http404
    if user.role_id not in entry:
        raise PermissionDenied
    if (form_key == "products" or product_edit) and user.role_id != Role.OWNER:
        raise PermissionDenied
    if product_edit:
        from catalog.models import Product

        if not Product.objects.filter(
            pk=form_key.removeprefix("product-edit-"), status="Đang kinh doanh"
        ).exists():
            raise Http404
    if inventory_edit:
        from inventory.models import Stock

        if not Stock.objects.filter(
            product_id=form_key.removeprefix("inventory-update-"),
            product__status="Đang kinh doanh",
        ).exists():
            raise Http404
    if order_edit:
        from orders.models import Order
        if not Order.objects.filter(pk=form_key.removeprefix("order-edit-"), status="Đang xử lý").exists():
            raise Http404
    if customer_edit:
        from customers.models import Customer

        if not Customer.objects.filter(
            pk=form_key.removeprefix("customer-edit-")
        ).exists():
            raise Http404
