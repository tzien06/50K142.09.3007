"""Existing draft JSON HTTP contract; policy and persistence are separate."""
import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .draft_policy import authorize_draft, allowed_fields
from .draft_selectors import read_draft
from .draft_services import save_draft, delete_draft


@login_required
@require_http_methods(["GET", "POST", "DELETE"])
def draft_view(request, form_key):
    authorize_draft(request.user, form_key)
    if request.method == "GET":
        payload = read_draft(request.user, form_key)
        response = JsonResponse({"payload": payload})
        response["Cache-Control"] = "no-store"
        return response
    if request.method == "DELETE":
        delete_draft(request.user, form_key)
        return JsonResponse({"ok": True})
    if len(request.body) > 32768:
        return JsonResponse({"error": "Có lỗi xảy ra!"}, status=400)
    try:
        payload = json.loads(request.body)
    except (ValueError, UnicodeDecodeError):
        return JsonResponse({"error": "Có lỗi xảy ra!"}, status=400)
    # Product prices are owner-only; order prices/passwords are never accepted.
    # Customer draft fields are checked on both read and write for the current role.
    allowed = allowed_fields(form_key, request.user.role_id)
    if (
        not isinstance(payload, dict)
        or set(payload) - allowed
        or any(
            not isinstance(v, (str, int, float, type(None))) for v in payload.values()
        )
    ):
        return JsonResponse({"error": "Có lỗi xảy ra!"}, status=400)
    save_draft(request.user, form_key, payload)
    return JsonResponse({"ok": True})
