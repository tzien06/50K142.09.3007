"""Read-only quote orchestration shared by SSR and JSON adapters."""
import json
from django.core.exceptions import ValidationError
from catalog.models import Product
from customers.models import Customer
from .models import Order
from . import services


def quote(customer_code, cart, order=None, units=None):
    if order:
        group = order['customer_group_id']
        customer = {'code': order['customer_id'], 'name': order['customer__name'], 'group__name': order['customer_group_name']}
    else:
        customer = Customer.objects.filter(pk=customer_code).values('code', 'name', 'group__name', 'group_id').first()
        if not customer:
            raise ValidationError('Không được để trống!')
        group = customer['group_id']
    try:
        raw_cart = json.loads(cart) if isinstance(cart, str) and cart else cart
    except (ValueError, TypeError):
        raw_cart = cart
    parsed = {} if raw_cart == {} or not cart else services.parse_cart(cart)
    old = {line.product_id: line for line in Order.objects.get(pk=order['code']).items.all()} if order else {}
    products = {p.pk: p for p in Product.objects.filter(pk__in=parsed)}
    lines, total = services.prices(parsed, group, products, old)
    unit_values = services.parse_units(units) if order else {}
    safe_lines = [{'product_id': line['product'].pk, 'product__name': line['product'].name,
                  'unit': unit_values.get(line['product'].pk, old[line['product'].pk].unit if line['product'].pk in old else line['product'].unit),
                   **{key: str(line[key]) for key in ('quantity', 'sale_price', 'subtotal')}} for line in lines]
    return {'customer': customer, 'items': safe_lines, 'total': str(total)}

