from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db import DatabaseError, transaction
from django.shortcuts import redirect, render
from django.views.decorators.http import require_http_methods
from .forms import LoginForm
from core.models import AuditLog, Draft
from core.drafts import has_content
from core.navigation import home_features


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    form = LoginForm(request, request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        login(request, form.user)
        return redirect("home")
    return render(request, "accounts/login.html", {"form": form})


@login_required
@require_http_methods(["GET", "POST"])
def logout_view(request):
    context = {
        "features": home_features(request.user.role_id),
        "role_name": request.user.role.name,
        "show_logout": True,
        "has_draft": any(has_content(row['form_key'], row['payload']) for row in Draft.objects.filter(user=request.user).values('form_key', 'payload')),
    }
    if request.method == "POST":
        if request.POST.get("action") != "confirm":
            return redirect("home")
        actor = request.user
        session_data = dict(request.session)
        try:
            with transaction.atomic():
                AuditLog.objects.create(actor=actor, action="logout")
                logout(request)
        except DatabaseError:
            request.session.update(session_data)
            request.user = actor
            context.update(show_logout=False, logout_error=True)
            return render(request, "core/home.html", context, status=503)
        return redirect("login")
    return render(request, "core/home.html", context)
