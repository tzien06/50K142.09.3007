"""All stock-changing order operations have one transaction boundary."""
import json
import time
from functools import wraps
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from uuid import UUID
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import OperationalError, connection
from django.db.models import F
from django.utils import timezone
from accounts.models import Role
from catalog.models import Product
from customers.models import Customer
from core.models import AuditLog, Draft
from core.transactions import write_atomic
from inventory.models import Stock, StockHistory
from .models import Order, OrderItem

PROCESSING = 'Đang xử lý'
MAXIMUM = Decimal('999999999')


def permitted(actor):
    if not actor.is_active or actor.role_id not in (Role.OWNER, Role.SALES):
        raise PermissionDenied


def atomic_write(function):
    @wraps(function)
    def wrapped(*args, **kwargs):
        # Retry the entire transaction, never an individual partially executed write.
        for attempt in range(6):
            try:
                with write_atomic():
                    return function(*args, **kwargs)
            except OperationalError as error:
                if connection.vendor != 'sqlite' or 'locked' not in str(error).lower() or attempt == 5:
                    raise
                time.sleep(.03 * (attempt + 1))
    return wrapped


def parse_cart(value):
    try:
        data = json.loads(value) if isinstance(value, str) else value
        if not isinstance(data, dict) or not data or len(data) > 100:
            raise ValueError
        result = {}
        for code, raw in data.items():
            if not isinstance(code, str) or not isinstance(raw, (str, int)) or isinstance(raw, bool):
                raise ValueError
            qty = Decimal(raw)
            if not qty.is_finite() or qty <= 0 or qty > Decimal('9999999.99') or qty != qty.quantize(Decimal('.01')):
                raise ValueError
            result[code] = qty
        return result
    except (ValueError, TypeError, InvalidOperation):
        raise ValidationError('Số lượng không hợp lệ!') from None


def sale_price(product, group, quantity):
    loyal = group in ('LETT', 'SITT')
    wholesale = group in ('SI', 'SITT') and quantity >= product.wholesale_threshold
    field = ('loyal_' if loyal else '') + ('wholesale_price' if wholesale else 'retail_price')
    return getattr(product, field)


def prices(cart, group, products, old=None):
    old = old or {}
    lines = []
    for code, qty in cart.items():
        product = products.get(code)
        if product is None or product.status != 'Đang kinh doanh':
            raise ValidationError('Sản phẩm không còn kinh doanh!')
        previous = old.get(code)
        price = previous.sale_price if previous and previous.quantity == qty else sale_price(product, group, qty)
        subtotal = (qty * price).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
        lines.append({'product': product, 'quantity': qty, 'sale_price': price, 'subtotal': subtotal,
                      'cost_price_at_sale': previous.cost_price_at_sale if previous else product.cost_price})
    total = sum((line['subtotal'] for line in lines), Decimal(0))
    if total > MAXIMUM:
        raise ValidationError('Tổng tiền vượt quá giới hạn cho phép!')
    return lines, total


def locked_order(code, version=None, operation='sửa'):
    try:
        order = Order.objects.select_for_update().get(pk=code)
    except Order.DoesNotExist:
        raise ValidationError('Không tìm thấy đơn hàng phù hợp!') from None
    if order.status != PROCESSING:
        raise ValidationError(f'Đơn hàng đã hoàn tất, không thể {operation}!' if order.status == 'Đã hoàn tất' else 'Đơn hàng đã xóa, không thể thay đổi!')
    if version is not None and order.version != version:
        raise ValidationError('Đơn hàng đã thay đổi. Vui lòng tải lại trước khi lưu!')
    return order


def stock_changes(cart, old, actor, order_code):
    codes = sorted(set(cart) | set(old))
    stocks = {s.product_id: s for s in Stock.objects.select_for_update().filter(product_id__in=codes).order_by('product_id')}
    for code in codes:
        delta = old.get(code, Decimal(0)) - cart.get(code, Decimal(0))
        stock = stocks.get(code)
        if stock is None or stock.quantity + delta < 0:
            raise ValidationError('Số lượng vượt quá tồn kho!')
        if stock.quantity + delta > Decimal('9999999.99'):
            raise ValidationError('Số lượng tồn vượt quá giới hạn cho phép!')
        if not delta:
            continue
        before = stock.quantity
        # Guard the actual UPDATE as well as the preceding row lock.
        changed = Stock.objects.filter(pk=stock.pk, quantity=before).update(quantity=F('quantity') + delta, updated_at=timezone.now())
        if changed != 1:
            raise ValidationError('Tồn kho đã thay đổi. Vui lòng thử lại!')
        StockHistory.objects.create(stock=stock, quantity=abs(delta), before=before, after=before + delta,
                                    kind='Nhập' if delta > 0 else 'Xuất', note=f'Đơn hàng {order_code}', actor=actor)


def parse_units(value):
    if value is None or value == '':
        return {}
    try:
        data = json.loads(value) if isinstance(value, str) else value
        if not isinstance(data, dict) or len(data) > 100:
            raise ValueError
        if any(not isinstance(key, str) or not isinstance(unit, str) or not 1 <= len(unit.strip()) <= 10 for key, unit in data.items()):
            raise ValueError
        return {key: unit.strip() for key, unit in data.items()}
    except (ValueError, TypeError):
        raise ValidationError('Đơn vị tính không hợp lệ!') from None


def write_lines(order, lines, units=None):
    existing = {item.product_id: item for item in order.items.all()}
    keep = []
    for line in lines:
        product = line['product']
        item = existing.get(product.pk) or OrderItem(order=order, product=product)
        item.unit = (units or {}).get(product.pk, item.unit if item.pk else product.unit) or 'kg'
        for field in ('quantity', 'sale_price', 'cost_price_at_sale', 'subtotal'):
            setattr(item, field, line[field])
        item.save()
        keep.append(item.pk)
    order.items.exclude(pk__in=keep).delete()


@atomic_write
def create_order(*, actor, customer_code, cart, submission_key):
    permitted(actor)
    try:
        key = UUID(str(submission_key))
    except (ValueError, TypeError):
        raise ValidationError('Có lỗi xảy ra!') from None
    previous = Order.objects.filter(submission_key=key).first()
    if previous:
        if previous.created_by_id != actor.pk:
            raise PermissionDenied
        return previous
    cart = parse_cart(cart)
    try:
        customer = Customer.objects.select_for_update().only('code', 'group_id').get(pk=customer_code)
    except Customer.DoesNotExist:
        raise ValidationError('Không được để trống!') from None
    products = {p.pk: p for p in Product.objects.select_for_update().filter(pk__in=cart).order_by('code')}
    lines, total = prices(cart, customer.group_id, products)
    order = Order.objects.create(code=Order.allocate_code(), total=total, customer=customer,
                                 customer_group_id=customer.group_id, customer_group_name=customer.group.name,
                                 created_by=actor, submission_key=key)
    stock_changes(cart, {}, actor, order.pk)
    write_lines(order, lines)
    Draft.objects.filter(user=actor, form_key='orders').delete()
    return order


@atomic_write
def update_order(*, actor, code, cart, version, units=None):
    permitted(actor)
    order = locked_order(code, version)
    cart = parse_cart(cart)
    unit_values = parse_units(units)
    old = {line.product_id: line for line in order.items.all()}
    products = {p.pk: p for p in Product.objects.select_for_update().filter(pk__in=sorted(set(cart) | set(old))).order_by('code')}
    lines, total = prices(cart, order.customer_group_id, products, old)
    stock_changes(cart, {key: item.quantity for key, item in old.items()}, actor, code)
    write_lines(order, lines, unit_values)
    order.total, order.updated_by, order.updated_at = total, actor, timezone.now()
    order.version += 1
    order.save(update_fields=['total', 'updated_by', 'updated_at', 'version'])
    AuditLog.objects.create(actor=actor, action='order_update', target=code,
                            details={'before': {key: str(item.quantity) for key, item in old.items()},
                                     'after': {key: str(qty) for key, qty in cart.items()},
                                     'units': {key: value for key, value in unit_values.items() if key in cart}, 'version': order.version})
    Draft.objects.filter(user=actor, form_key='order-edit-' + code).delete()
    return order


@atomic_write
def delete_order(*, actor, code):
    permitted(actor)
    order = locked_order(code, operation='xóa')
    old = {line.product_id: line.quantity for line in order.items.all()}
    stock_changes({}, old, actor, code)
    order.status, order.deleted_by, order.deleted_at = 'Đã xóa', actor, timezone.now()
    order.version += 1
    order.save(update_fields=['status', 'deleted_by', 'deleted_at', 'version'])
    AuditLog.objects.create(actor=actor, action='order_delete', target=code)
    return order


@atomic_write
def pay_order(*, actor, code):
    permitted(actor)
    order = locked_order(code, operation='xác nhận thanh toán')
    order.status, order.paid_by, order.paid_at = 'Đã hoàn tất', actor, timezone.now()
    order.version += 1
    order.save(update_fields=['status', 'paid_by', 'paid_at', 'version'])
    AuditLog.objects.create(actor=actor, action='payment_confirm', target=code)
    return order
