from django.contrib import messages
from django.db import DatabaseError, IntegrityError
from django.http import Http404
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from core.models import Draft
from core.navigation import menu_features
from .models import User, Role
from .forms import EmployeeForm
from .permissions import roles_required
from . import services


def list_context(request):
    employees = list(
        User.objects.filter(is_active=True, role_id__in=services.EMPLOYEE_ROLES)
        .order_by("created_at", "phone")
        .values("phone", "full_name", "role_id", "role__name")
    )
    selected_phone = request.GET.get("selected", request.POST.get("selected", ""))
    selected = next(
        (employee for employee in employees if employee["phone"] == selected_phone),
        None,
    )
    return {
        "employees": employees,
        "selected": selected,
        "features": menu_features(request.user.role_id),
    }


def safe_list_context(request):
    try:
        return list_context(request)
    except DatabaseError:
        return {
            "employees": [],
            "features": menu_features(request.user.role_id),
            "error": "Có lỗi xảy ra!",
        }


@roles_required(Role.OWNER)
@require_http_methods(["GET"])
def employee_list(request):
    context = safe_list_context(request)
    if request.GET.get("action") == "delete":
        if context.get("selected"):
            context["confirm_delete"] = True
        elif not context.get("error"):
            context["error"] = "Vui lòng chọn tài khoản cần xóa"
    return render(
        request,
        "accounts/employees.html",
        context,
        status=503 if context.get("error") == "Có lỗi xảy ra!" else 200,
    )


@roles_required(Role.OWNER)
@require_http_methods(["GET", "POST"])
def employee_add(request):
    form = EmployeeForm(request.POST if request.method == "POST" else None)
    context = {"form": form, "features": menu_features(request.user.role_id)}
    if request.method == "POST":
        try:
            if form.is_valid():
                try:
                    services.create_employee(form.cleaned_data, request.user)
                except IntegrityError:
                    if User.objects.filter(pk=form.cleaned_data["phone"]).exists():
                        form.add_error("phone", "Tên đăng nhập đã tồn tại")
                    else:
                        context["save_error"] = True
                else:
                    messages.success(request, "Cập nhật thành công!")
                    return redirect("employee-list")
        except DatabaseError:
            context["save_error"] = True
    return render(
        request,
        "accounts/employee_form.html",
        context,
        status=503 if context.get("save_error") else 200,
    )


@roles_required(Role.OWNER)
@require_http_methods(["POST"])
def employee_delete(request):
    if request.POST.get("action") != "confirm":
        return redirect("employee-list")
    try:
        services.delete_employee(request.POST.get("selected", ""), request.user)
    except DatabaseError:
        context = safe_list_context(request)
        context["error"] = "Có lỗi xảy ra!"
        return render(request, "accounts/employees.html", context, status=503)
    messages.success(request, "Cập nhật thành công!")
    return redirect("employee-list")


@roles_required(Role.OWNER)
@require_http_methods(["POST"])
def employee_cancel(request):
    Draft.objects.filter(user=request.user, form_key="accounts").delete()
    return redirect("employee-list")
