from decimal import Decimal
from django.contrib import messages
from django.core import signing
from django.core.exceptions import ValidationError, ObjectDoesNotExist
from django.db import DatabaseError
from django.http import Http404
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from accounts.models import Role
from accounts.permissions import roles_required
from core.navigation import menu_features
from .forms import keyword, ReceiptForm
from .selectors import stock_rows, filter_rows, overview_data
from . import services


def context(request, mode):
    titles = {'stock': 'Xem số lượng tồn kho', 'lookup': 'Tra cứu tồn kho', 'choose': 'Cập nhật tồn kho', 'overview': 'Quản lý tồn kho', 'update': 'Cập nhật tồn kho'}
    return {'mode': mode, 'title': titles[mode], 'features': menu_features(request.user.role_id), 'back_url': reverse('inventory-choose' if mode == 'update' else 'inventory-home') if mode != 'stock' else '/', 'statuses': ['Hết hàng', 'Sắp hết', 'Còn đủ']}


def listing(request, mode):
    ctx = context(request, mode)
    q = request.GET.get('q', '').strip()
    if mode == 'stock' and request.GET.get('all') == '1':
        q = ''
    status = request.GET.get('status', '')
    searched = 'search' in request.GET or bool(q or status or request.GET.get('product')) or request.GET.get('all') == '1'
    ctx.update(query=q, selected_status=status, searched=searched, result=searched, rows=[])
    try:
        q = keyword(q)
        if status and status not in ctx['statuses']:
            raise ValidationError('Từ khóa không hợp lệ')
        if searched and not q and not status and not request.GET.get('product') and request.GET.get('all') != '1' and mode != 'choose':
            raise ValidationError('Vui lòng nhập từ khóa hoặc nhấn Xem tất cả' if mode == 'stock' else 'Vui lòng nhập từ khóa hoặc chọn trạng thái tồn')
    except ValidationError as exc:
        ctx.update(field_error=exc.messages[0], result=False)
    try:
        rows = stock_rows() if mode != 'stock' or (searched and not ctx.get('field_error')) else []
        if not ctx.get('field_error'):
            rows = filter_rows(rows, q, status, request.GET.get('product', ''))
        ctx['rows'] = rows
    except DatabaseError:
        ctx['error'] = 'Có lỗi xảy ra!'
    return render(request, 'inventory/list.html', ctx, status=503 if ctx.get('error') else 200)


@roles_required(Role.OWNER, Role.SALES)
@require_http_methods(['GET'])
def stock_view(request):
    return listing(request, 'stock')


@roles_required(Role.OWNER, Role.WAREHOUSE)
@require_http_methods(['GET'])
def lookup(request):
    return listing(request, 'lookup')


@roles_required(Role.OWNER, Role.WAREHOUSE)
@require_http_methods(['GET'])
def choose(request):
    return listing(request, 'choose')


@roles_required(Role.OWNER, Role.WAREHOUSE)
@require_http_methods(['GET'])
def overview(request):
    ctx = context(request, 'overview')
    try:
        rows = stock_rows()
        ctx.update(overview_data(rows))
    except DatabaseError:
        ctx['error'] = 'Có lỗi xảy ra!'
    return render(request, 'inventory/overview.html', ctx, status=503 if ctx.get('error') else 200)


@roles_required(Role.OWNER, Role.WAREHOUSE)
@require_http_methods(['GET', 'POST'])
def update(request, code):
    ctx = context(request, 'update')
    form = ReceiptForm(request.POST if request.method == 'POST' else None)
    ctx['form'] = form
    try:
        row = next((r for r in stock_rows() if r['product_id'] == code), None)
        if row is None:
            raise Http404
        ctx['stock'] = row
        if request.method == 'POST' and form.is_valid():
            qty = form.cleaned_data['quantity']
            if row['quantity'] + qty > Decimal('9999999.99'):
                form.add_error('quantity', 'Số lượng không hợp lệ')
            elif request.POST.get('confirm'):
                try:
                    payload = signing.loads(request.POST.get('token', ''), salt='inventory-receipt', max_age=900)
                    if payload != {'actor': request.user.pk, 'code': code, 'quantity': str(qty), 'note': form.cleaned_data['note'], 'before': str(row['quantity'])}:
                        raise signing.BadSignature
                    services.receive(code=row['code'], quantity=qty, note=form.cleaned_data['note'], actor=request.user, expected=payload['before'])
                except (signing.BadSignature, ValidationError, ObjectDoesNotExist):
                    ctx['confirmation_error'] = 'Tồn kho đã thay đổi. Vui lòng kiểm tra và xác nhận lại.'
                else:
                    messages.success(request, 'Cập nhật tồn kho thành công!')
                    return redirect('inventory-choose')
            else:
                ctx.update(confirm=True, after=row['quantity'] + qty, token=signing.dumps({'actor': request.user.pk, 'code': code, 'quantity': str(qty), 'note': form.cleaned_data['note'], 'before': str(row['quantity'])}, salt='inventory-receipt'))
    except DatabaseError:
        ctx['error'] = 'Có lỗi xảy ra!'
    return render(request, 'inventory/update.html', ctx, status=503 if ctx.get('error') else 200)
