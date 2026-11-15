from decimal import Decimal, ROUND_HALF_UP
from django.core.exceptions import ValidationError, PermissionDenied
from django.db import transaction
from accounts.models import Role
from core.models import AuditLog, Draft
from .models import Stock, StockHistory


@transaction.atomic
def receive(*, code, quantity, note, actor, expected):
    if actor.role_id not in (Role.OWNER, Role.WAREHOUSE) or not actor.is_active:
        raise PermissionDenied
    stock = Stock.objects.select_for_update().get(pk=code, product__status='Đang kinh doanh')
    if stock.quantity != Decimal(expected):
        raise ValidationError('Tồn kho đã thay đổi. Vui lòng kiểm tra và xác nhận lại.')
    if quantity <= 0 or quantity + stock.quantity > Decimal('9999999.99'):
        raise ValidationError('Số lượng không hợp lệ')
    before = stock.quantity
    stock.quantity += quantity
    stock.last_received = quantity
    stock.minimum = (quantity * Decimal('0.2')).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    stock.save(update_fields=['quantity', 'last_received', 'minimum', 'updated_at'])
    history = StockHistory.objects.create(stock=stock, quantity=quantity, before=before, after=stock.quantity, kind='Nhập', note=note, actor=actor)
    AuditLog.objects.create(actor=actor, action='inventory_update', target=stock.product_id, details={'history': history.pk, 'before': str(before), 'quantity': str(quantity), 'after': str(stock.quantity), 'minimum': str(stock.minimum)})
    Draft.objects.filter(user=actor, form_key='inventory-update-' + stock.product_id).delete()
    return stock
