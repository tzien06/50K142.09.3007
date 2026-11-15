from datetime import datetime, time, timedelta
from decimal import Decimal, ROUND_HALF_UP
from django.utils import timezone
from orders.models import OrderItem
from customers.constants import GROUPS


def period_label(data):
    first, last = data['first'], data['last']
    if data['period'] == 'month':
        return f'Tháng {first:%m/%Y}'
    if data['period'] == 'quarter':
        return f'Quý {(first.month - 1) // 3 + 1}/{first.year}'
    return ('Tuần ' if data['period'] == 'week' else '') + f'{first:%d/%m/%Y} – {last:%d/%m/%Y}'


def build_report(data):
    zone = timezone.get_current_timezone()
    first = timezone.make_aware(datetime.combine(data['first'], time.min), zone)
    # date.max has no next day; use inclusive final instant only in that case.
    try:
        last = timezone.make_aware(datetime.combine(data['last'] + timedelta(days=1), time.min), zone)
        date_filter = {'order__created_at__gte': first, 'order__created_at__lt': last}
    except OverflowError:
        last = timezone.make_aware(datetime.combine(data['last'], time.max), zone)
        date_filter = {'order__created_at__gte': first, 'order__created_at__lte': last}
    lines = OrderItem.objects.filter(order__status='Đã hoàn tất', **date_filter)
    if data.get('product'):
        lines = lines.filter(product_id=data['product'])
    if data.get('group'):
        lines = lines.filter(order__customer_group_id=data['group'])
    grouped = {}
    for line in lines.values('order__customer_group_id', 'order__customer_group_name', 'product_id', 'product__name', 'subtotal', 'quantity', 'cost_price_at_sale'):
        key = (line['order__customer_group_id'], line['product_id'])
        row = grouped.setdefault(key, {'group_code': key[0], 'group_name': line['order__customer_group_name'], 'product_code': key[1], 'product_name': line['product__name'], 'revenue': Decimal(0), 'cost': Decimal(0)})
        row['revenue'] += line['subtotal']
        row['cost'] += (line['quantity'] * line['cost_price_at_sale']).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    group_order = {code: index for index, (code, _) in enumerate(GROUPS)}
    rows = sorted(grouped.values(), key=lambda row: (group_order.get(row['group_code'], 99), row['product_code']))
    for row in rows:
        row['profit'] = row['revenue'] - row['cost']
    totals = {key: sum((row[key] for row in rows), Decimal(0)) for key in ('revenue', 'cost', 'profit')}
    return {'rows': rows, **totals}




def workbook_bytes(report, summary):
    """Compatibility entry point for existing callers and patches."""
    from .exporters import workbook_bytes as render_workbook
    return render_workbook(report, summary)
