from django.db import transaction
from django.http import Http404
from core.models import Draft
from .models import User, Role

EMPLOYEE_ROLES = (Role.SALES, Role.WAREHOUSE)


@transaction.atomic
def create_employee(data, actor):
    if data["role"] not in EMPLOYEE_ROLES:
        raise ValueError("Vai trò nhân viên không hợp lệ")
    user = User.objects.create_user(
        phone=data["phone"],
        password=data["password"],
        full_name=data["full_name"],
        role_id=data["role"],
    )
    Draft.objects.filter(user=actor, form_key="accounts").delete()
    return user


@transaction.atomic
def delete_employee(phone, actor):
    try:
        user = User.objects.select_for_update().get(
            pk=phone, is_active=True, role_id__in=EMPLOYEE_ROLES
        )
    except User.DoesNotExist as error:
        raise Http404 from error
    user.deleted_by = actor
    user.delete()
