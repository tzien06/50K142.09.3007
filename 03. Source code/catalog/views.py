import unicodedata
import json
from urllib.parse import urlencode
from django.contrib import messages
from django.core import signing
from django.core.exceptions import ValidationError
from django.db import DatabaseError, IntegrityError
from django.http import Http404, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods
from accounts.models import Role
from accounts.permissions import roles_required
from core.navigation import menu_features
from .forms import ProductForm, PRICE_FIELDS
from .models import Product
from . import services, selectors
from .codes import reserve_code

CODE_SALT = "catalog.product-code"


def common(request):
    features = menu_features(request.user.role_id)
    return {
        "features": features,
        "is_owner": request.user.role_id == Role.OWNER,
        "back_url": reverse("product-list"),
        "back_icon": "arrow-left",
    }


def list_context(request):
    context = common(request)
    query = request.GET.get("q", "").strip()
    context.update(
        query=query,
        searching=bool(query),
        return_query=urlencode({"q": query, "page": request.GET.get("page", "1")}),
    )
    context["list_url"] = reverse("product-list") + "?" + context["return_query"]
    page = selectors.product_page(query, request.GET.get("page"))
    context.update(
        page_obj=page,
        products=list(page.object_list),
        no_results=bool(query) and page.paginator.count == 0,
    )
    start = max(1, min(page.number - 1, page.paginator.num_pages - 2))
    context['page_numbers'] = range(start, min(start + 3, page.paginator.num_pages + 1))
    return context


def safe_list_context(request):
    try:
        return list_context(request)
    except DatabaseError:
        return {
            **common(request),
            "products": [],
            "load_error": True,
            "list_url": reverse("product-list"),
            "query": request.GET.get("q", ""),
        }


@roles_required(Role.OWNER, Role.SALES)
@require_http_methods(["GET"])
def product_list(request):
    context = safe_list_context(request)
    return render(
        request,
        "catalog/list.html",
        context,
        status=503 if context.get("load_error") else 200,
    )


def money(value):
    return f"{value:,.0f}".replace(",", ".") + " VNĐ"


@roles_required(Role.OWNER, Role.SALES)
@require_http_methods(["GET"])
def product_detail(request, code):
    context = common(request)
    try:
        product = selectors.product_data(code, context["is_owner"])
    except DatabaseError:
        return render(
            request,
            "catalog/unavailable.html",
            {**context, "title": "Chi tiết sản phẩm"},
            status=503,
        )
    if product is None:
        raise Http404
    labels = [
        ("code", "Mã sản phẩm"),
        ("name", "Tên sản phẩm"),
        ("unit", "Đơn vị tính"),
    ]
    if context["is_owner"]:
        labels.append(("cost_price", "Giá nhập"))
    labels += [
        ("retail_price", "Giá bán lẻ"),
        ("wholesale_price", "Giá bán sỉ"),
        ("loyal_retail_price", "Giá lẻ KH thân thiết"),
        ("loyal_wholesale_price", "Giá sỉ KH thân thiết"),
        ("wholesale_threshold", "Số lượng đạt mức sỉ"),
        ("status", "Trạng thái"),
    ]
    context["rows"] = [
        {
            "label": label,
            "value": (
                money(product[key])
                if key in PRICE_FIELDS
                else (
                    "Kg"
                    if key == "unit" and product[key].lower() == "kg"
                    else product[key]
                )
            ),
            "status": key == "status",
        }
        for key, label in labels
    ]
    return render(request, "catalog/detail.html", context)


def add_validation_errors(form, error):
    if hasattr(error, "message_dict"):
        for field, errors in error.message_dict.items():
            for message in errors:
                form.add_error(field if field in form.fields else None, message)
    else:
        form.add_error(None, error)


@roles_required(Role.OWNER)
@require_http_methods(["GET", "POST"])
def product_add(request):
    context = {**common(request), "title": "Thêm sản phẩm", "draft_key": "products"}
    token = request.POST.get("code_token", "")
    code = ""
    form = ProductForm(
        request.POST if request.method == "POST" else None, initial={"unit": "Kg"}
    )
    try:
        if request.method == "POST":
            try:
                code, token = reserve_code(request.POST.get('name', ''), request.user, token)
            except ValueError:
                context.update(form=form, code='', code_token=token, save_error=True)
                return render(request, 'catalog/form.html', context, status=503)
            except (signing.BadSignature, KeyError, TypeError):
                return render(
                    request,
                    "catalog/unavailable.html",
                    {**context, "title": "Thêm sản phẩm"},
                    status=400,
                )
            if form.is_valid():
                try:
                    services.create_product(code, form.cleaned_data, request.user)
                except ValidationError as error:
                    add_validation_errors(form, error)
                except IntegrityError:
                    if Product.objects.filter(
                        name_key=unicodedata.normalize(
                            "NFC", form.cleaned_data["name"]
                        ).casefold()
                    ).exists():
                        form.add_error("name", "Tên sản phẩm đã tồn tại")
                    else:
                        context["save_error"] = True
                else:
                    messages.success(request, "Thêm sản phẩm thành công!")
                    return redirect("product-list")
    except DatabaseError:
        context["save_error"] = True
    context.update(form=form, code=code, code_token=token)
    return render(
        request,
        "catalog/form.html",
        context,
        status=503 if context.get("save_error") else 200,
    )


@roles_required(Role.OWNER)
@require_http_methods(['POST'])
def product_code(request):
    try:
        payload = json.loads(request.body)
        name, token = payload.get('name', ''), payload.get('code_token', '')
        if not isinstance(name, str) or not isinstance(token, str) or len(name) > 100:
            raise ValueError
        code, token = reserve_code(name, request.user, token)
    except (ValueError, TypeError, AttributeError, KeyError, signing.BadSignature):
        return JsonResponse({'error': 'Có lỗi xảy ra!'}, status=400)
    except DatabaseError:
        return JsonResponse({'error': 'Có lỗi xảy ra!'}, status=503)
    response = JsonResponse({'code': code, 'code_token': token})
    response['Cache-Control'] = 'no-store'
    return response


@roles_required(Role.OWNER)
@require_http_methods(["GET", "POST"])
def product_edit(request, code):
    context = {
        **common(request),
        "title": "Sửa sản phẩm",
        "editing": True,
        "code": code,
        "draft_key": f"product-edit-{code}",
    }
    try:
        product = Product.objects.get(pk=code, status=services.ACTIVE)
    except Product.DoesNotExist:
        raise Http404
    except DatabaseError:
        return render(request, "catalog/unavailable.html", context, status=503)
    initial = {
        key: (
            f"{getattr(product, key):,.0f}".replace(",", ".")
            if key in PRICE_FIELDS
            else getattr(product, key)
        )
        for key in ("name", "unit") + PRICE_FIELDS
    }
    if initial["unit"].lower() == "kg":
        initial["unit"] = "Kg"
    form = ProductForm(
        request.POST if request.method == "POST" else None,
        initial=initial,
        product=product,
    )
    unchanged = not form.is_bound or not form.has_changed()
    if request.method == "POST":
        try:
            if form.is_valid():
                unchanged = not form.has_business_changes()
                if services.update_product(code, form.cleaned_data, request.user):
                    messages.success(request, "Cập nhật thông tin thành công!")
                    return redirect("product-list")
        except ValidationError as error:
            add_validation_errors(form, error)
        except IntegrityError:
            if (
                Product.objects.filter(
                    name_key=unicodedata.normalize(
                        "NFC", form.cleaned_data["name"]
                    ).casefold()
                )
                .exclude(pk=code)
                .exists()
            ):
                form.add_error("name", "Tên sản phẩm đã tồn tại")
            else:
                context["save_error"] = True
        except DatabaseError:
            context["save_error"] = True
    context.update(form=form, unchanged=unchanged)
    return render(
        request,
        "catalog/form.html",
        context,
        status=503 if context.get("save_error") else 200,
    )


@roles_required(Role.OWNER)
@require_http_methods(["GET", "POST"])
def product_delete(request, code):
    context = safe_list_context(request)
    try:
        if not Product.objects.filter(pk=code, status=services.ACTIVE).exists():
            raise Http404
        if request.method == "POST" and request.POST.get("action") == "confirm":
            services.delete_product(code)
            messages.success(request, "Xóa sản phẩm thành công!")
            return redirect(context["list_url"])
        if request.method == "POST":
            return redirect(context["list_url"])
        context["blocked"] = selectors.in_processing_order(code)
        context["confirm_delete"] = not context["blocked"]
    except services.ProductInProcessingOrder:
        context["blocked"] = True
    except DatabaseError:
        context["delete_error"] = True
    return render(
        request,
        "catalog/list.html",
        context,
        status=503 if context.get("delete_error") else 200,
    )
