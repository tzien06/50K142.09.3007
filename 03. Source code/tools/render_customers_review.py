"""Render all 50 D.* states using real views and an isolated database."""

import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django

django.setup()
from django.db import DatabaseError, transaction
from django.test import Client
from django.test.utils import (
    setup_test_environment,
    setup_databases,
    teardown_databases,
)
from accounts.models import User
from customers.models import Customer
from orders.models import Order
from core.management.commands.bootstrap_prod import bootstrap_reference_data

setup_test_environment()
database = setup_databases(verbosity=0, interactive=False)
root = Path("artifacts/customers")
root.mkdir(parents=True, exist_ok=True)
manifest = []


def capture(prefix, response, **state):
    source = next(Path("docs/screens").glob(prefix + "_*.png"))
    (root / (source.stem + ".html")).write_bytes(response.content)
    manifest.append({"name": source.stem, "status": response.status_code, **state})


try:
    bootstrap_reference_data()
    owner = User.objects.create_user(
        "0900000001", "Demo@12345", full_name="Chủ cửa hàng", role_id="CH"
    )
    sales = User.objects.create_user(
        "0900000002", "Demo@12345", full_name="Nhân viên bán hàng", role_id="BH"
    )
    names = [
        ("Nguyễn Văn An", "0912345678", "SI"),
        ("Trần Thị Bình", "0987654321", "LE"),
        ("Lê Hoàng Cường", "0903111222", "LETT"),
        ("Phạm Minh Dũng", "0911222333", "SITT"),
        ("Đỗ Thu Hà", "0933444555", "LETT"),
    ]
    names += [(f"Vũ Văn {i}", "094000" + f"{i:04}", "LE") for i in range(7)]
    for i, (name, phone, group) in enumerate(names, 1):
        row = Customer.objects.create(
            code=f"KH{i:08}",
            name=name,
            phone=phone,
            group_id=group,
            address="25 Hàng Bạc, Hoàn Kiếm, Hà Nội",
            note="Hay lấy hàng sáng thứ 7",
        )
        # Match illustrative order in initial screenshots; keys retain name for search.
        Customer.objects.filter(pk=row.pk).update(name_key=f"{i:03} " + row.name_key)
    for i in range(12):
        Order.objects.create(
            code=f"DH{i+1:05}",
            customer_id="KH00000002",
            total=1550000,
            status="Đã hoàn tất",
            customer_group_id="LE",
            customer_group_name="Khách lẻ",
            created_by=owner,
        )
    client = Client()

    def login(role):
        client.force_login(owner if role == "CH" else sales)

    login("CH")
    base = "/khach-hang/"
    detail = base + "KH00000002/"
    edit = detail + "sua/"
    group = detail + "phan-loai/"
    capture("D.1.01", client.get(base))
    capture("D.1.02", client.get(base), query_value="Nguyễn")
    capture("D.1.03", client.get(base), query_value="0987654321")
    capture("D.1.04", client.get(base), dropdown=True)
    for number, params in [
        ("05", {"q": "Nguyễn"}),
        ("06", {"q": "0987654321"}),
        ("07", {"group": "LETT"}),
        ("08", {"q": "xyz"}),
    ]:
        capture("D.1." + number, client.get(base, params))
    with patch("customers.views.list_context", side_effect=DatabaseError):
        capture("D.1.09", client.get(base))
        capture("D.1.10", client.get(base, {"q": "Nguyễn"}))
    capture("D.1.11", client.get(detail))
    login("BH")
    capture("D.1.12", client.get(base))
    capture("D.1.13", client.get(base), query_value="Bình")
    capture("D.1.14", client.get(base, {"q": "Bình"}))
    capture("D.1.15", client.get(base, {"q": "xyz"}))
    with patch("customers.views.list_context", side_effect=DatabaseError):
        capture("D.1.16", client.get(base))
        capture("D.1.17", client.get(base, {"q": "Bình"}))
    capture("D.1.18", client.get(detail))
    login("CH")
    new = {
        "name": "Nguyễn Thị Lan",
        "phone": "0901234567",
        "address": "45 Lý Thường Kiệt, Hà Nội",
        "note": "Khách quen của chợ",
    }
    capture("D.2.01", client.get(base + "them/"))
    capture("D.2.02", client.get(base + "them/"), input_values=new)
    for number, changes in [
        ("03", {"name": ""}),
        ("04", {"phone": ""}),
        ("05", {"name": "", "phone": ""}),
        ("06", {"phone": "09012345"}),
        ("07", {"phone": "0987654321"}),
    ]:
        capture("D.2." + number, client.post(base + "them/", {**new, **changes}))
    for role, number in [("CH", "08"), ("BH", "09")]:
        login(role)
        with transaction.atomic():
            for row in Customer.objects.all():
                row.save(update_fields=["name"])
            capture("D.2." + number, client.post(base + "them/", new, follow=True))
            transaction.set_rollback(True)
    login("CH")
    capture("D.2.10", client.get(base + "them/"), input_values=new, hover_cancel=True)
    capture("D.2.11", client.get(base))
    current = {
        "name": "Trần Thị Bình",
        "phone": "0987654321",
        "address": "25 Hàng Bạc, Hoàn Kiếm, Hà Nội",
        "note": "Hay lấy hàng sáng thứ 7",
    }
    capture("D.3.01", client.get(edit))
    login("BH")
    capture("D.3.02", client.get(edit))
    login("CH")
    for number, changes in [
        ("03", {"name": ""}),
        ("04", {"phone": ""}),
        ("05", {"name": "", "phone": ""}),
        ("06", {"phone": "098765"}),
        ("07", {"phone": "0912345678"}),
    ]:
        capture("D.3." + number, client.post(edit, {**current, **changes}))
    login("BH")
    capture("D.3.08", client.post(edit, {**current, "name": ""}))
    for role, number in [("CH", "09"), ("BH", "10")]:
        login(role)
        with transaction.atomic():
            capture("D.3." + number, client.post(edit, current, follow=True))
            transaction.set_rollback(True)
    changed = {"name": "Trần Thị Bình Lan", "address": "30 Hàng Bạc, Hoàn Kiếm, Hà Nội"}
    login("CH")
    capture("D.3.11", client.get(edit), input_values=changed, hover_cancel=True)
    capture("D.3.12", client.get(detail))
    login("BH")
    capture("D.3.13", client.get(edit), input_values=changed, hover_cancel=True)
    capture("D.3.14", client.post(base + "huy/", {"code": "KH00000002"}, follow=True))
    login("CH")
    capture("D.4.01", client.get(group))
    capture("D.4.02", client.get(group), selected_group="LETT")
    capture("D.4.03", client.get(group), selected_group="SI")
    with transaction.atomic():
        capture("D.4.04", client.post(group, {"group": "SI"}, follow=True))
        transaction.set_rollback(True)
    with patch("customers.services.change_group", side_effect=DatabaseError):
        capture("D.4.05", client.post(group, {"group": "SI"}))
    capture("D.4.06", client.get(group), selected_group="LETT", hover_cancel=True)
    capture("D.4.07", client.get(detail))
    assert len(manifest) == len(list(Path("docs/screens").glob("D.*.png"))) == 50
    (root / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("Rendered all 50 customer states in isolated database.")
finally:
    teardown_databases(database, verbosity=0)
