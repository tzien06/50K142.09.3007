from django.contrib import messages
from django.db import DatabaseError, IntegrityError
from django.http import Http404
from django.shortcuts import render, redirect
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from accounts.models import Role
from accounts.permissions import roles_required
from core.models import Draft
from core.navigation import menu_features
from .models import Customer
from .forms import CustomerForm, GroupForm, GROUPS, PHONE_ADD_ERROR
from .selectors import customer_data, customer_page
from . import services


def common(request):
    return {
        "owner": request.user.role_id == Role.OWNER,
        "features": menu_features(request.user.role_id),
        "groups": GROUPS,
        "back_url": reverse("customer-list"),
    }


def money(value):
    return f"{value:,.0f}".replace(",", ".") + " VND"


def list_context(request):
    context = common(request)
    query = request.GET.get("q", "").strip()
    group = request.GET.get("group", "")
    if group not in dict(GROUPS):
        group = ""
    context.update(query=query, search_group=group, searching=bool(query or group))
    page = customer_page(query, group, context["owner"], request.GET.get("page"))
    context.update(
        customers=list(page.object_list),
        page_obj=page,
        no_results=context["searching"] and page.paginator.count == 0,
    )
    start = max(1, min(page.number - 1, page.paginator.num_pages - 2))
    context["page_numbers"] = range(start, min(start + 3, page.paginator.num_pages + 1))
    return context


@roles_required(Role.OWNER, Role.SALES)
@require_http_methods(["GET"])
def customer_list(request):
    try:
        context = list_context(request)
    except DatabaseError:
        context = {
            **common(request),
            "customers": [],
            "query": request.GET.get("q", ""),
            "searching": bool(request.GET.get("q") or request.GET.get("group")),
            "error": "Có lỗi xảy ra!",
        }
    return render(
        request,
        "customers/list.html",
        context,
        status=503 if context.get("error") else 200,
    )


def detail_context(request, code):
    context = common(request)
    row = customer_data(code, request.user)
    fields = [("name", "Tên khách hàng")]
    if context["owner"]:
        fields.append(("phone", "Số điện thoại"))
    fields += [
        ("address", "Địa chỉ"),
        ("note", "Ghi chú"),
        ("group__name", "Nhóm khách hàng"),
    ]
    if context["owner"]:
        fields += [("total_orders", "Tổng số đơn"), ("total_revenue", "Tổng doanh thu")]
    context.update(
        customer=row,
        rows=[
            {
                "label": label,
                "value": (
                    money(row[key])
                    if key == "total_revenue"
                    else (row[key] or "" if key != "total_orders" else row[key])
                ),
            }
            for key, label in fields
        ],
    )
    return context


@roles_required(Role.OWNER, Role.SALES)
@require_http_methods(["GET"])
def customer_detail(request, code):
    try:
        context = detail_context(request, code)
        context['compact'] = request.session.pop('customer_cancel_compact', None) == code and not context['owner']
    except DatabaseError:
        return render(
            request,
            "customers/unavailable.html",
            {**common(request), "title": "Chi tiết khách hàng"},
            status=503,
        )
    return render(request, "customers/detail.html", context)


def clean_post(request, editing):
    fields = ["name", "address", "note"]
    if not editing or request.user.role_id == Role.OWNER:
        fields.append("phone")
    return {key: request.POST.get(key, "") for key in fields}


def form_view(request, code=None):
    context = {
        **common(request),
        "editing": bool(code),
        "title": "Sửa thông tin khách hàng" if code else "Thêm khách hàng",
        "code": code,
        "draft_key": f"customer-edit-{code}" if code else "customer-add",
    }
    initial = {}
    if code:
        fields = ["code", "name", "address", "note"] + (
            ["phone"] if context["owner"] else []
        )
        try:
            initial = Customer.objects.filter(pk=code).values(*fields).first()
        except DatabaseError:
            return render(request, "customers/unavailable.html", context, status=503)
        if not initial:
            raise Http404
        context["back_url"] = reverse("customer-detail", args=[code])
    form = CustomerForm(
        clean_post(request, bool(code)) if request.method == "POST" else None,
        initial=initial,
        code=code,
        owner=context["owner"],
    )
    if request.method == "POST":
        try:
            if form.is_valid():
                try:
                    if code:
                        services.update_customer(code, form.cleaned_data, request.user)
                    else:
                        services.create_customer(form.cleaned_data, request.user)
                except IntegrityError:
                    if (
                        "phone" in form.fields
                        and Customer.objects.filter(phone=form.cleaned_data["phone"])
                        .exclude(pk=code or "")
                        .exists()
                    ):
                        form.add_error(
                            "phone",
                            "Số điện thoại này đã tồn tại" if code else PHONE_ADD_ERROR,
                        )
                    else:
                        context["save_error"] = True
                else:
                    messages.success(
                        request,
                        (
                            "Cập nhật thông tin khách hàng thành công"
                            if code
                            else "Thêm khách hàng thành công"
                        ),
                    )
                    return (
                        redirect("customer-detail", code=code)
                        if code
                        else redirect("customer-list")
                    )
        except DatabaseError:
            context["save_error"] = True
    form.redact_phone()
    context["form"] = form
    return render(
        request,
        "customers/form.html",
        context,
        status=503 if context.get("save_error") else 200,
    )


@roles_required(Role.OWNER, Role.SALES)
@require_http_methods(["GET", "POST"])
def customer_add(request):
    return form_view(request)


@roles_required(Role.OWNER, Role.SALES)
@require_http_methods(["GET", "POST"])
def customer_edit(request, code):
    return form_view(request, code)


@roles_required(Role.OWNER)
@require_http_methods(["GET", "POST"])
def customer_group(request, code):
    try:
        context = detail_context(request, code)
    except DatabaseError:
        return render(
            request, "customers/unavailable.html", common(request), status=503
        )
    row = context["customer"]
    form = GroupForm(
        request.POST if request.method == "POST" else None,
        initial={"group": row["group_id"]},
    )
    if request.method == "POST":
        if request.POST.get("action") == "cancel":
            return redirect("customer-detail", code=code)
        if form.is_valid():
            try:
                changed = services.change_group(code, form.cleaned_data["group"])
            except (DatabaseError, ValueError):
                context["error"] = "Thay đổi phân loại thất bại!"
                return render(request, "customers/detail.html", context, status=503)
            if changed:
                messages.success(request, "Thay đổi phân loại khách hàng thành công")
            return redirect("customer-detail", code=code)
    selected_group = form["group"].value()
    context.update(
        show_group=True,
        group_form=form,
        selected_group=selected_group,
        same_group=selected_group == row["group_id"],
        revenue=money(row["total_revenue"]),
    )
    return render(request, "customers/detail.html", context)


@roles_required(Role.OWNER, Role.SALES)
@require_http_methods(["POST"])
def customer_cancel(request):
    code = request.POST.get("code", "")
    key = f"customer-edit-{code}" if code else "customer-add"
    Draft.objects.filter(user=request.user, form_key=key).delete()
    if code and request.user.role_id == Role.SALES:
        request.session['customer_cancel_compact'] = code
    return redirect("customer-detail", code=code) if code else redirect("customer-list")
