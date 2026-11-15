from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import render, redirect
from .draft_views import draft_view  # URL/import compatibility.
from .navigation import FEATURES, home_features, menu_features
from accounts.models import Role
from accounts.permissions import roles_required


@roles_required(Role.OWNER, Role.SALES, Role.WAREHOUSE)
def home(request):
    return render(
        request,
        "core/home.html",
        {
            "features": home_features(request.user.role_id),
            "role_name": request.user.role.name,
        },
    )


@login_required
def feature(request, key):
    entry = next((f for f in FEATURES if f[0] == key), None)
    if entry is None:
        raise Http404
    if request.user.role_id not in entry[3]:
        raise PermissionDenied
    if key == "products":
        return redirect("product-list")
    if key == "accounts":
        return redirect("employee-list")
    if key == "stock":
        return redirect("stock-view")
    if key == "inventory":
        return redirect("inventory-home")
    if key == "orders":
        return redirect("order-home")
    if key == "reports":
        return redirect("report-filter")
    if key in ("customers", "customer-search", "customer-edit"):
        return redirect("customer-list")
    if key == "customer-add":
        return redirect("customer-add")
    return render(
        request,
        "core/developing.html",
        {"title": entry[1], "features": menu_features(request.user.role_id)},
    )


def forbidden(request, exception):
    return render(request, "403.html", status=403)


def csrf_failure(request, reason=""):
    return render(request, "403.html", status=403)
