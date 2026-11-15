import unicodedata
from django.db import transaction
from django.http import Http404
from accounts.models import Role
from core.codes import next_code
from core.models import Draft
from .models import Customer, CustomerGroup
from .constants import GROUPS


@transaction.atomic
def create_customer(data, actor):
    code = next_code("customer", "KH", 8, Customer)
    customer = Customer(
        code=code,
        name=data["name"],
        phone=data["phone"],
        address=data["address"],
        note=data["note"] or None,
        group_id="LE",
    )
    customer.save(force_insert=True)
    Draft.objects.filter(user=actor, form_key="customer-add").delete()
    return code


@transaction.atomic
def update_customer(code, data, actor):
    if not Customer.objects.select_for_update().filter(pk=code).values("code").first():
        raise Http404
    updates = {key: data[key] for key in ("name", "address", "note")}
    updates["name_key"] = unicodedata.normalize("NFC", data["name"]).casefold()
    if actor.role_id == Role.OWNER:
        updates["phone"] = data["phone"]
    Customer.objects.filter(pk=code).update(**updates)
    Draft.objects.filter(user=actor, form_key=f"customer-edit-{code}").delete()


@transaction.atomic
def change_group(code, group):
    if group not in dict(GROUPS) or not CustomerGroup.objects.filter(pk=group).exists():
        raise ValueError("Phân loại không hợp lệ")
    row = (
        Customer.objects.select_for_update()
        .filter(pk=code)
        .values("code", "group_id")
        .first()
    )
    if not row:
        raise Http404
    if row["group_id"] == group:
        return False
    Customer.objects.filter(pk=code).update(group_id=group)
    return True
