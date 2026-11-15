"""Render B1.1–B1.10 through real views in an isolated test database."""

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
from core.management.commands.bootstrap_prod import bootstrap_reference_data
from accounts.models import User

setup_test_environment()
database = setup_databases(verbosity=0, interactive=False)
root = Path("artifacts/accounts")
root.mkdir(parents=True, exist_ok=True)
manifest = []


def capture(prefix, response, password_typed=False):
    name = next(Path("docs/screens").glob(prefix + "_*.png")).stem
    (root / (name + ".html")).write_bytes(response.content)
    manifest.append(
        {"name": name, "status": response.status_code, "password_typed": password_typed}
    )


try:
    bootstrap_reference_data()
    owner = User.objects.create_user(
        "0900000001", "Demo@12345", full_name="Chủ cửa hàng", role_id="CH"
    )
    for phone, name, role in [
        ("0912345678", "Nguyễn Thị Lan", "BH"),
        ("0987654321", "Trần Văn Minh", "KHO"),
        ("0912456789", "Mai Thanh Phương", "BH"),
    ]:
        User.objects.create_user(phone, "Employee@123", full_name=name, role_id=role)
    client = Client()
    client.force_login(owner)
    capture("B1.1", client.get("/tai-khoan/"))
    capture("B1.2", client.get("/tai-khoan/them/"))
    capture("B1.3", client.post("/tai-khoan/them/", {}))
    data = {
        "phone": "0934567890",
        "password": "1234567",
        "full_name": "Phạm Hoàng An",
        "role": "KHO",
    }
    capture(
        "B1.4", client.post("/tai-khoan/them/", {**data, "phone": "0912345678"}), True
    )
    with patch("accounts.services.create_employee", side_effect=DatabaseError):
        capture("B1.5", client.post("/tai-khoan/them/", data), True)
    with transaction.atomic():
        capture("B1.6", client.post("/tai-khoan/them/", data, follow=True))
        transaction.set_rollback(True)
    capture("B1.7", client.get("/tai-khoan/", {"selected": "0987654321"}))
    capture(
        "B1.8",
        client.get("/tai-khoan/", {"selected": "0987654321", "action": "delete"}),
    )
    capture("B1.10", client.get("/tai-khoan/"))
    capture(
        "B1.9",
        client.post(
            "/tai-khoan/xoa/",
            {"selected": "0987654321", "action": "confirm"},
            follow=True,
        ),
    )
    (root / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Rendered {len(manifest)} account states in isolated database.")
finally:
    teardown_databases(database, verbosity=0)
