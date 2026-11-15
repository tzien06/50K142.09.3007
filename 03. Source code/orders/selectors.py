from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404
from catalog.models import Product
from customers.models import Customer
from core.text import search_key
from .models import Order, OrderItem


def customers(query):
    rows = Customer.objects.order_by('name_key').values('code', 'name', 'name_key', 'group_id', 'group__name')
    return [row for row in rows if search_key(query) in search_key(row.pop('name_key'))][:20] if query.strip() else []


def products():
    return list(Product.objects.filter(status='Đang kinh doanh').order_by('created_at', 'code').values('code', 'name', 'unit', 'stock__quantity'))


def selected_customer(code):
    return Customer.objects.filter(pk=code).values('code', 'name', 'group__name').first()


def order_data(code):
    # Never send model instances containing private cost/phone fields to templates.
    row = get_object_or_404(Order.objects.values('code', 'created_at', 'status', 'total', 'customer_id', 'customer__name', 'customer_group_id', 'customer_group_name', 'version'), pk=code)
    row['items'] = list(OrderItem.objects.filter(order_id=code).values('product_id', 'product__name', 'quantity', 'unit', 'sale_price', 'subtotal'))
    row['editable'] = row['status'] == 'Đang xử lý'
    return row


def order_page(q, first, last, status, page_number):
    rows = Order.objects.all()
    if q:
        rows = rows.filter(Q(code__icontains=q) | Q(customer__name_key__contains=search_key(q)))
    if first:
        rows = rows.filter(created_at__date__gte=first)
    if last:
        rows = rows.filter(created_at__date__lte=last)
    if status:
        rows = rows.filter(status=status)
    page = Paginator(rows.order_by('-created_at', '-code').values('code', 'created_at', 'status', 'customer__name'), 3).get_page(page_number)
    return page


def overview():
    rows = Order.objects.all()
    return dict(total=rows.count(), processing=rows.filter(status='Đang xử lý').count(), completed=rows.filter(status='Đã hoàn tất').count(),
                   rows=list(rows.order_by('-created_at', '-code').values('code', 'created_at', 'status', 'customer__name')[:4]))
