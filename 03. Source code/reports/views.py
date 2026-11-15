from urllib.parse import urlencode
from django.contrib import messages
from django.db import DatabaseError
from django.http import HttpResponse, JsonResponse
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from accounts.models import Role
from accounts.permissions import roles_required
from core.navigation import menu_features
from .forms import ReportFilterForm
from . import services

owner_only = roles_required(Role.OWNER)


def filter_data(request):
    return {key: request.GET.get(key, 'month' if key == 'period' else '') for key in ('period', 'start', 'end', 'product', 'group')}


def common(request):
    return {'title': 'Báo cáo doanh thu', 'features': menu_features(request.user.role_id)}


def filter_context(request, data):
    form = ReportFilterForm(data)
    form.is_valid()
    return {**common(request), 'form': form, 'selected': data, 'periods': [('week', 'Tuần'), ('month', 'Tháng'), ('quarter', 'Quý')],
            'product_choices': form.fields['product'].choices, 'group_choices': form.fields['group'].choices}


def report_context(request):
    ctx = filter_context(request, filter_data(request))
    form = ctx['form']
    if not form.is_valid():
        ctx['show_errors'] = True
        return ctx
    data = form.cleaned_data
    ctx.update(services.build_report(data), result=True)
    product_label = dict(form.fields['product'].choices)[data['product']] if data['product'] else 'Tất cả sản phẩm'
    group_label = dict(form.fields['group'].choices)[data['group']] if data['group'] else 'Tất cả nhóm'
    ctx['summary'] = services.period_label(data) + ' · ' + product_label + ' · ' + group_label
    ctx['filter_query'] = urlencode(form.parameters())
    ctx['export_url'] = reverse('report-export') + '?' + ctx['filter_query']
    ctx['edit_url'] = reverse('report-filter') + '?' + ctx['filter_query']
    return ctx


@owner_only
@require_http_methods(['GET'])
def index(request):
    try:
        ctx = filter_context(request, filter_data(request))
    except DatabaseError:
        ctx = {**common(request), 'error': 'Có lỗi xảy ra!'}
    response = render(request, 'reports/page.html', ctx, status=503 if ctx.get('error') else 200)
    response['Cache-Control'] = 'private, no-store'
    return response


@owner_only
@require_http_methods(['GET'])
def result(request):
    try:
        ctx = report_context(request)
    except DatabaseError:
        ctx = {**common(request), 'error': 'Có lỗi xảy ra!'}
    response = render(request, 'reports/page.html', ctx, status=503 if ctx.get('error') else (200 if ctx.get('result') else 400))
    response['Cache-Control'] = 'private, no-store'
    return response


@owner_only
@require_http_methods(['POST'])
def cancel(request):
    messages.success(request, 'Hủy thành công')
    return redirect('report-filter')


@owner_only
@require_http_methods(['GET'])
def export(request):
    try:
        ctx = report_context(request)
        if not ctx.get('result'):
            return JsonResponse({'error': 'Điều kiện báo cáo không hợp lệ!'}, status=400)
        if not ctx['rows']:
            return JsonResponse({'error': 'Không có dữ liệu giao dịch trong khoảng thời gian này'}, status=400)
        content = services.workbook_bytes(ctx, ctx['summary'])
    except (DatabaseError, OSError, ValueError):
        return JsonResponse({'error': 'Có lỗi xảy ra!'}, status=503)
    response = HttpResponse(content, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = 'attachment; filename="bao-cao-doanh-thu.xlsx"'
    response['Cache-Control'] = 'private, no-store'
    response['X-Content-Type-Options'] = 'nosniff'
    return response
