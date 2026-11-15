import json
import uuid
from datetime import datetime
from urllib.parse import urlencode
from decimal import Decimal
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.db import DatabaseError
from django.http import JsonResponse, Http404
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from accounts.models import Role
from accounts.permissions import roles_required
from core.draft_selectors import read_draft
from core.draft_services import store_picker_draft
from core.navigation import menu_features
from . import services, selectors
from .quoting import quote  # Preserve existing import/call contract.

allowed = roles_required(Role.OWNER, Role.SALES)
STATUSES = ['Đã xóa', 'Đang xử lý', 'Đã hoàn tất']


def common(request, title, back='order-home'):
    return {'title': title, 'features': menu_features(request.user.role_id), 'back_url': reverse(back), 'statuses': STATUSES}


def listing_url(request):
    query = request.GET.urlencode()
    return reverse('order-list') + ('?' + query if query else '')


def order_list_context(request):
    ctx = common(request, 'Tra cứu đơn hàng')
    q, start, end, status = [request.GET.get(key, '').strip() for key in ('q', 'start', 'end', 'status')]
    ctx.update(query=q, start=start, end=end, selected_status=status, searching=bool(q or start or end or status))
    try:
        def date(value):
            for pattern in ['%d/%m/%Y', '%Y-%m-%d']:
                try:
                    return datetime.strptime(value, pattern).date()
                except ValueError:
                    pass
            raise ValueError
        first, last = date(start) if start else None, date(end) if end else None
        if (first and last and first > last) or (status and status not in STATUSES) or len(q) > 100:
            raise ValueError
    except ValueError:
        ctx['filter_error'] = 'Điều kiện tìm kiếm không hợp lệ!'
        return ctx
    page = selectors.order_page(q, first, last, status, request.GET.get('page'))
    ctx.update(rows=list(page.object_list), page_obj=page)
    offset = max(1, min(page.number - 1, page.paginator.num_pages - 2))
    ctx['page_numbers'] = range(offset, min(offset + 3, page.paginator.num_pages + 1))
    ctx['page_filters'] = '&start=' + start + '&end=' + end + '&status=' + status
    return ctx


@allowed
@require_http_methods(['GET'])
def home(request):
    ctx = common(request, 'Quản lý đơn hàng')
    try:
        ctx.update(selectors.overview())
    except DatabaseError:
        ctx['error'] = 'Có lỗi xảy ra!'
    return render(request, 'orders/home.html', ctx, status=503 if ctx.get('error') else 200)


@allowed
@require_http_methods(['GET'])
def listing(request):
    try:
        ctx = order_list_context(request)
    except DatabaseError:
        ctx = common(request, 'Tra cứu đơn hàng')
        ctx['error'] = 'Có lỗi xảy ra!'
    return render(request, 'orders/list.html', ctx, status=503 if ctx.get('error') else 200)




@allowed
@require_http_methods(['GET'])
def customer_search(request):
    try:
        return JsonResponse({'rows': selectors.customers(request.GET.get('q', '')[:100])})
    except DatabaseError:
        return JsonResponse({'error': 'Có lỗi xảy ra!'}, status=503)


@allowed
@require_http_methods(['POST'])
def preview(request, code=None):
    try:
        order = selectors.order_data(code) if code else None
        if order and not order['editable']:
            raise ValidationError('Đơn hàng không còn ở trạng thái Đang xử lý!')
        return JsonResponse(quote(request.POST.get('customer_code'), request.POST.get('cart', '{}'), order, request.POST.get('units')))
    except ValidationError as error:
        return JsonResponse({'error': error.messages[0]}, status=400)
    except DatabaseError:
        return JsonResponse({'error': 'Có lỗi xảy ra!'}, status=503)


def draft_payload(request, key):
    return read_draft(request.user, key)


@allowed
@require_http_methods(['GET', 'POST'])
def form(request, code=None):
    ctx = common(request, 'Sửa đơn hàng' if code else 'Tạo đơn hàng', 'order-list' if code else 'order-home')
    ctx.update(editing=bool(code), draft_key='order-edit-' + code if code else 'orders', items=[], total=0)
    data = request.POST if request.method == 'POST' else {}
    try:
        order = selectors.order_data(code) if code else None
        if order and not order['editable']:
            messages.error(request, 'Đơn hàng đã hoàn tất, không thể sửa!' if order['status'] == 'Đã hoàn tất' else 'Đơn hàng đã xóa, không thể sửa!')
            return redirect(reverse('order-list') + '?' + urlencode({'status': order['status']}))
        ctx['order'] = order
        if code:
            ctx['products'] = selectors.products()
        initial = {'cart': json.dumps({row['product_id']: str(row['quantity']) for row in order['items']}), 'customer_code': order['customer_id'], 'version': str(order['version'])} if order else {'cart': '{}', 'submission_key': str(uuid.uuid4())}
        initial.update(draft_payload(request, ctx['draft_key']))
        if request.method == 'POST':
            initial.update({key: data.get(key, '') for key in ('cart', 'customer_code', 'version', 'submission_key', 'units')})
        ctx.update(initial=initial, bound=request.method == 'POST')
        if not code and initial.get('customer_code'):
            ctx['customer'] = selectors.selected_customer(initial['customer_code'])
        try:
            preview_data = quote(initial.get('customer_code'), initial.get('cart', '{}'), order, initial.get('units'))
            ctx.update(preview_data, preview_data=preview_data)
        except ValidationError as error:
            if request.method == 'POST':
                ctx['validation_error'] = error.messages[0]
            if order:
                try:
                    raw_cart = json.loads(initial.get('cart', '{}'))
                    if not isinstance(raw_cart, dict):
                        raw_cart = {}
                except (ValueError, TypeError):
                    raw_cart = {}
                safe_items = [dict(item, quantity=raw_cart.get(item['product_id'], str(item['quantity']))) for item in order['items']]
                preview_data = {'customer': {'code': order['customer_id'], 'name': order['customer__name'], 'group__name': order['customer_group_name']}, 'items': safe_items, 'total': str(order['total'])}
                ctx.update(preview_data, preview_data=preview_data)
        if request.method == 'POST':
            if not initial.get('customer_code') and not code:
                ctx['customer_error'] = 'Không được để trống!'
            if initial.get('cart', '{}') in ('', '{}'):
                ctx['cart_error'] = 'Không được để trống!'
            if ctx.get('cart_error') or ctx.get('customer_error'):
                ctx.pop('validation_error', None)
            if not ctx.get('validation_error') and not ctx.get('cart_error') and not ctx.get('customer_error'):
                try:
                    if code:
                        order_obj = services.update_order(actor=request.user, code=code, cart=initial['cart'], version=int(initial.get('version', '-1')), units=initial.get('units'))
                    else:
                        order_obj = services.create_order(actor=request.user, customer_code=initial['customer_code'], cart=initial['cart'], submission_key=initial.get('submission_key'))
                except (ValidationError, ValueError) as error:
                    ctx['validation_error'] = error.messages[0] if isinstance(error, ValidationError) else 'Có lỗi xảy ra!'
                else:
                    messages.success(request, 'Cập nhật đơn hàng thành công!' if code else 'Tạo đơn hàng thành công!')
                    return redirect('order-detail', code=order_obj.pk)
    except DatabaseError:
        ctx['error'] = 'Có lỗi xảy ra!'
    return render(request, 'orders/form.html', ctx, status=503 if ctx.get('error') else 200)


@allowed
@require_http_methods(['GET', 'POST'])
def picker(request, code=None):
    ctx = common(request, 'Chọn sản phẩm')
    ctx['back_url'] = reverse('order-edit', kwargs={'code': code}) if code else reverse('order-create')
    ctx.update(editing=bool(code), draft_key='order-edit-' + code if code else 'orders', query=request.GET.get('q', ''))
    try:
        order = selectors.order_data(code) if code else None
        if order and not order['editable']:
            raise Http404
        initial = {'cart': json.dumps({row['product_id']: str(row['quantity']) for row in order['items']}), 'customer_code': order['customer_id'], 'version': str(order['version'])} if order else {'cart': '{}'}
        initial.update(draft_payload(request, ctx['draft_key']))
        ctx.update(initial=initial, products=selectors.products())
        reserved = {line['product_id']: line['quantity'] for line in order['items']} if order else {}
        if request.method == 'POST':
            raw = request.POST.get('cart', '{}')
            ctx['initial']['cart'] = raw
            try:
                cart = services.parse_cart(raw) if raw != '{}' else {}
                available = {p['code']: p['stock__quantity'] for p in ctx['products']}
                reserved = {line['product_id']: line['quantity'] for line in order['items']} if order else {}
                for product, quantity in cart.items():
                    if product not in available or quantity > (available[product] or Decimal(0)) + reserved.get(product, 0):
                        raise ValidationError('Số lượng vượt quá tồn kho!')
            except ValidationError as error:
                ctx['validation_error'] = error.messages[0]
            else:
                store_picker_draft(request.user, ctx['draft_key'], initial)
                return redirect('order-edit', code=code) if code else redirect('order-create')
        for product in ctx['products']:
            product['available_quantity'] = (product['stock__quantity'] or Decimal(0)) + reserved.get(product['code'], 0)
            try:
                value = json.loads(ctx['initial']['cart']).get(product['code'], '')
            except (ValueError, AttributeError, TypeError):
                value = ''
            product['selected_quantity'] = value
            if request.method == 'POST' and value != '':
                try:
                    parsed = services.parse_cart({product['code']: value})
                    if parsed[product['code']] > product['available_quantity']:
                        raise ValidationError('Số lượng vượt quá tồn kho!')
                except ValidationError as error:
                    product['quantity_error'] = error.messages[0]
        if any(product.get('quantity_error') for product in ctx['products']):
            ctx.pop('validation_error', None)
    except DatabaseError:
        ctx['error'] = 'Có lỗi xảy ra!'
    return render(request, 'orders/picker.html', ctx, status=503 if ctx.get('error') else 200)


@allowed
@require_http_methods(['GET'])
def detail(request, code):
    ctx = common(request, 'Chi tiết đơn hàng', 'order-list')
    for message in messages.get_messages(request):
        if str(message) == 'Tạo đơn hàng thành công!':
            ctx['title'] = 'Tạo đơn hàng'
        elif str(message) == 'Cập nhật đơn hàng thành công!':
            ctx['title'] = 'Sửa đơn hàng'
            ctx['updated_success'] = True
    try:
        ctx['order'] = selectors.order_data(code)
    except DatabaseError:
        ctx['error'] = 'Có lỗi xảy ra!'
    return render(request, 'orders/detail.html', ctx, status=503 if ctx.get('error') else 200)


@allowed
@require_http_methods(['GET', 'POST'])
def action(request, code, kind):
    if kind not in ('delete', 'pay'):
        raise Http404
    template = 'orders/list.html' if kind == 'delete' else 'orders/detail.html'
    try:
        order = selectors.order_data(code)
        ctx = order_list_context(request) if kind == 'delete' else common(request, 'Chi tiết đơn hàng', 'order-list')
        ctx['order'] = order
        if not order['editable']:
            if kind == 'delete':
                request.GET = request.GET.copy()
                request.GET['status'] = order['status']
                ctx.update(order_list_context(request))
            if kind == 'delete':
                text = 'Đơn hàng đã hoàn tất, không thể xóa!' if order['status'] == 'Đã hoàn tất' else 'Đơn hàng đã xóa, không thể xóa!'
            else:
                text = 'Đơn hàng không còn ở trạng thái Đang xử lý!'
            ctx['blocked'] = text
            return render(request, template, ctx, status=409 if request.method == 'POST' else 200)
        if request.method == 'POST':
            if request.POST.get('confirm') != '1':
                return redirect(listing_url(request)) if kind == 'delete' else redirect('order-detail', code=code)
            try:
                (services.delete_order if kind == 'delete' else services.pay_order)(actor=request.user, code=code)
            except ValidationError as error:
                ctx['blocked'] = error.messages[0]
            except DatabaseError:
                ctx['error'] = 'Có lỗi xảy ra!'
            else:
                messages.success(request, 'Xóa đơn hàng thành công!' if kind == 'delete' else 'Xác nhận thanh toán thành công!')
                return redirect(listing_url(request)) if kind == 'delete' else redirect('order-detail', code=code)
        else:
            ctx.update(confirm_kind=kind, action_code=code)
    except DatabaseError:
        ctx = common(request, 'Tra cứu đơn hàng' if kind == 'delete' else 'Chi tiết đơn hàng')
        ctx['error'] = 'Có lỗi xảy ra!'
    return render(request, template, ctx, status=503 if ctx.get('error') else 200)
