"""Render all A1/A2/A3 states with real views in an isolated test database."""

import json
import os
import sys
from datetime import timedelta
from io import StringIO
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django

django.setup()
from django.core.management import call_command
from django.db import DatabaseError, transaction
from django.test import Client
from django.test.utils import (
    setup_databases,
    teardown_databases,
    setup_test_environment,
)
from django.utils import timezone
from accounts.models import User
from catalog.models import Product
from core.models import IdentifierSequence
from customers.models import Customer
from orders.models import Order, OrderItem

setup_test_environment()
database = setup_databases(verbosity=0, interactive=False)
root = Path("artifacts/catalog")
root.mkdir(parents=True, exist_ok=True)
manifest = []


def capture(prefix, response):
    source = next(Path("docs/screens").glob(prefix + "*.png"))
    name = source.stem
    (root / (name + ".html")).write_bytes(response.content)
    manifest.append(
        {"name": name, "source": str(source), "status": response.status_code}
    )


try:
    call_command("seed_demo", stdout=StringIO())
    ordered = [
        "CA001",
        "CA002",
        "MUC01",
        "MUC02",
        "CA003",
        "MUC03",
        "MUC04",
        "MUC05",
        "MUC06",
        "TOM01",
    ]
    for i, code in enumerate(ordered):
        Product.objects.filter(pk=code).update(
            created_at=timezone.now() - timedelta(days=i + 1)
        )
    product = Product.objects.get(pk="CA001")
    product.cost_price = 180000
    product.retail_price = 220000
    product.wholesale_price = 200000
    product.loyal_retail_price = 215000
    product.loyal_wholesale_price = 195000
    product.save()
    product = Product.objects.get(pk="CA003")
    product.name = "Cá bò da"
    product.save()
    client = Client()
    owner = User.objects.get(role_id="CH")
    client.force_login(owner)
    capture("A1.1", client.get("/san-pham/"))
    capture("A1.2", client.get("/san-pham/", {"q": "Cá Đét"}))
    capture("A1.3", client.get("/san-pham/", {"q": "xyz"}))
    with patch("catalog.views.list_context", side_effect=DatabaseError):
        capture("A1.4", client.get("/san-pham/"))
    capture("A1.5", client.get("/san-pham/CA001/"))
    client.force_login(User.objects.get(role_id="BH"))
    capture("A1.6", client.get("/san-pham/CA001/"))
    client.force_login(owner)
    IdentifierSequence.objects.update_or_create(
        namespace="product-CA", defaults={"value": 4}
    )
    response = client.get("/san-pham/them/")
    capture("A2.1", response)
    token = client.post('/san-pham/cap-ma/', json.dumps({'name': 'Cá chỉ vàng'}), content_type='application/json').json()['code_token']
    data = {
        "code_token": token,
        "name": "Cá chỉ vàng",
        "unit": "Kg",
        "wholesale_threshold": "10",
        "cost_price": "230.000",
        "retail_price": "280.000",
        "wholesale_price": "260.000",
        "loyal_retail_price": "270.000",
        "loyal_wholesale_price": "250.000",
    }
    empty = {key: "" for key in data}
    empty.update(code_token=token, unit="Kg")
    capture("A2.2", client.post("/san-pham/them/", empty))
    capture(
        "A2.3",
        client.post(
            "/san-pham/them/",
            {
                **data,
                "name": "Cá Đét nguyên đầu",
                "wholesale_threshold": "1",
                "cost_price": "abc",
                "retail_price": "0",
            },
        ),
    )
    with patch("catalog.services.create_product", side_effect=DatabaseError):
        capture("A2.4", client.post("/san-pham/them/", data))
    with transaction.atomic():
        capture("A2.5", client.post("/san-pham/them/", data, follow=True))
        transaction.set_rollback(True)
    capture("A3.1_form-sua-nut-luu-vo-hieu", client.get("/san-pham/CA001/sua/"))
    data = {
        "name": "Cá Đét nguyên đầu",
        "unit": "Kg",
        "cost_price": "180.000",
        "retail_price": "230.000",
        "wholesale_price": "200.000",
        "loyal_retail_price": "215.000",
        "loyal_wholesale_price": "195.000",
    }
    with patch("catalog.services.update_product", return_value=False):
        capture(
            "A3.2_da-chinh-sua-nut-luu-bat", client.post("/san-pham/CA001/sua/", data)
        )
    capture(
        "A3.3_nhap-sai-thong-tin",
        client.post(
            "/san-pham/CA001/sua/",
            {
                **data,
                "name": "Cá Đét bấm đầu",
                "unit": "",
                "cost_price": "abc",
                "retail_price": "220.000",
            },
        ),
    )
    with patch("catalog.services.update_product", side_effect=DatabaseError):
        capture("A3.4_loi-ket-noi-khi-luu", client.post("/san-pham/CA001/sua/", data))
    with transaction.atomic():
        capture("A3.5", client.post("/san-pham/CA001/sua/", data, follow=True))
        transaction.set_rollback(True)
    capture("A3.1_xac-nhan-xoa", client.get("/san-pham/CA001/xoa/"))
    with transaction.atomic():
        capture(
            "A3.2_xoa-thanh-cong",
            client.post("/san-pham/CA001/xoa/", {"action": "confirm"}, follow=True),
        )
        transaction.set_rollback(True)
    with transaction.atomic():
        order = Order.objects.create(
            code="DH00130",
            total=1,
            customer=Customer.objects.first(),
            customer_group_id="LE",
            customer_group_name="Khách lẻ",
            created_by=owner,
        )
        OrderItem.objects.create(
            order=order,
            product_id="CA001",
            quantity=1,
            sale_price=1,
            cost_price_at_sale=1,
            subtotal=1,
        )
        capture(
            "A3.3_san-pham-trong-don-dang-xu-ly",
            client.post("/san-pham/CA001/xoa/", {"action": "confirm"}),
        )
        transaction.set_rollback(True)
    with patch("catalog.services.delete_product", side_effect=DatabaseError):
        capture(
            "A3.4_loi-ket-noi-khi-xoa",
            client.post("/san-pham/CA001/xoa/", {"action": "confirm"}),
        )
    (root / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"Rendered {len(manifest)} product states in isolated database.")
finally:
    teardown_databases(database, verbosity=0)
