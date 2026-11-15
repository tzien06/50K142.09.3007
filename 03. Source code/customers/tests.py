import json
import unicodedata
from decimal import Decimal
from io import StringIO
from unittest.mock import patch
from django.core.management import call_command
from django.db import DatabaseError, IntegrityError, connection
from django.test import Client, TestCase
from django.test.utils import CaptureQueriesContext
from accounts.models import User
from core.models import Draft
from orders.models import Order, OrderItem
from .models import Customer
from . import services


class CustomerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())

    def login(self, role="CH"):
        self.user = User.objects.get(role_id=role)
        self.client.force_login(self.user)
        return self.user

    def data(self, **updates):
        return {
            "name": "Nguyễn Thị Lan mới",
            "phone": "0901234567",
            "address": "45 Lý Thường Kiệt, Hà Nội",
            "note": "Khách quen của chợ",
            **updates,
        }

    def order(self, customer, status="Đã hoàn tất", total=1000):
        return Order.objects.create(
            code=Order.allocate_code(),
            customer=customer,
            total=total,
            status=status,
            customer_group_id=customer.group_id,
            customer_group_name=customer.group.name,
            created_by=self.user,
        )

    def test_roles_all_routes_and_aliases(self):
        for role in ["CH", "BH", "KHO"]:
            self.login(role)
            for path in [
                "/khach-hang/",
                "/khach-hang/them/",
                "/khach-hang/KH00000001/",
                "/khach-hang/KH00000001/sua/",
            ]:
                self.assertEqual(
                    self.client.get(path).status_code, 403 if role == "KHO" else 200
                )
            for method in ["get", "post"]:
                if role != "CH":
                    self.assertEqual(
                        getattr(self.client, method)(
                            "/khach-hang/KH00000001/phan-loai/"
                        ).status_code,
                        403,
                    )
                if role == "KHO":
                    for path in [
                        "/khach-hang/them/",
                        "/khach-hang/KH00000001/sua/",
                        "/khach-hang/huy/",
                    ]:
                        self.assertEqual(
                            getattr(self.client, method)(path).status_code, 403
                        )
        self.client.logout()
        self.assertEqual(self.client.get("/khach-hang/").status_code, 302)

    def test_staff_projection_html_context_sql_and_no_aggregates(self):
        self.login()
        customer = Customer.objects.get(pk="KH00000001")
        customer.phone = "0987654321"
        customer.save()
        self.order(customer, total=876543210)
        self.login("BH")
        for path in [
            "/khach-hang/",
            "/khach-hang/KH00000001/",
            "/khach-hang/KH00000001/sua/",
        ]:
            with CaptureQueriesContext(connection) as captured:
                response = self.client.get(path)
            for secret in [
                "0987654321",
                "876543210",
                "876.543.210",
                "Tổng số đơn",
                "Tổng doanh thu",
                "total_orders",
                "total_revenue",
            ]:
                self.assertNotContains(response, secret)
            for context in response.context:
                for value in context.flatten().values():
                    self.assertNotIsInstance(value, Customer)
            if "customer" in response.context:
                self.assertNotIn("phone", response.context["customer"])
                self.assertNotIn("total_orders", response.context["customer"])
            for query in captured:
                sql = query["sql"]
                self.assertNotIn("orders_order", sql)
                if "customers_customer" in sql:
                    self.assertNotIn('"phone"', sql)
        self.assertContains(
            self.client.get("/khach-hang/KH00000001/sua/"), "**********"
        )

    def test_owner_detail_has_totals_with_completed_revenue_only(self):
        self.login()
        customer = Customer.objects.get(pk="KH00000001")
        self.order(customer, total=1000)
        self.order(customer, status="Đang xử lý", total=2000)
        self.order(customer, status="Đã xóa", total=4000)
        response = self.client.get("/khach-hang/KH00000001/")
        self.assertEqual(response.context["customer"]["total_orders"], 2)
        self.assertEqual(response.context["customer"]["total_revenue"], Decimal(1000))
        self.assertContains(response, customer.phone)
        self.assertContains(response, "1.000 VND")

    def test_search_unicode_owner_phone_group_and_staff_name_only(self):
        self.login()
        customer = Customer.objects.get(pk="KH00000001")
        response = self.client.get(
            "/khach-hang/", {"q": unicodedata.normalize("NFD", "NGUYỄN")}
        )
        self.assertContains(response, customer.name)
        self.assertContains(
            self.client.get("/khach-hang/", {"q": customer.phone}), customer.name
        )
        response = self.client.get("/khach-hang/", {"group": "SITT"})
        self.assertTrue(
            all(
                row["group__name"] == "Khách sỉ thân thiết"
                for row in response.context["customers"]
            )
        )
        self.login("BH")
        response = self.client.get("/khach-hang/", {"q": customer.phone})
        self.assertEqual(response.context["customers"], [])
        response = self.client.get("/khach-hang/", {"phone": customer.phone})
        self.assertFalse(response.context["searching"])
        self.assertNotContains(response, customer.phone)

    def test_list_order_pagination_and_read_only(self):
        self.login()
        before = list(Customer.objects.values())
        response = self.client.get("/khach-hang/")
        self.assertEqual(len(response.context["customers"]), 3)
        names = [row["name"] for row in response.context["customers"]]
        self.assertEqual(names, sorted(names, key=lambda name: name.casefold()))
        response = self.client.get("/khach-hang/", {"group": "LE", "page": 2})
        self.assertEqual(response.status_code, 200)
        self.client.get("/khach-hang/KH00000001/")
        self.assertEqual(before, list(Customer.objects.values()))
        self.login("BH")
        self.assertEqual(len(self.client.get("/khach-hang/").context["customers"]), 4)

    def test_no_results_and_empty_query(self):
        self.login()
        self.assertContains(
            self.client.get("/khach-hang/", {"q": "xyz"}),
            "Không tìm thấy khách hàng phù hợp!",
        )
        self.assertFalse(
            self.client.get("/khach-hang/", {"q": "  "}).context["searching"]
        )

    def test_create_for_both_roles_forces_retail_and_safe_redirect(self):
        for role, phone in [("CH", "0901234567"), ("BH", "0901234568")]:
            self.login(role)
            data = self.data(phone=phone, group="SITT", group_id="SI", code="EVIL")
            response = self.client.post("/khach-hang/them/", data, follow=True)
            self.assertContains(response, "Thêm khách hàng thành công")
            customer = Customer.objects.get(phone=phone)
            self.assertEqual(customer.group_id, "LE")
            self.assertRegex(customer.code, r"^KH[0-9]{8}$")
            if role == "BH":
                self.assertNotContains(response, phone)
            self.assertFalse(Customer.objects.filter(pk="EVIL").exists())

    def test_required_invalid_phone_and_lengths(self):
        self.login()
        response = self.client.post("/khach-hang/them/", {})
        self.assertContains(response, "Không được để trống", count=2)
        for phone in ["12345", "12345678901", "abcdefghij"]:
            response = self.client.post("/khach-hang/them/", self.data(phone=phone))
            self.assertIn("phone", response.context["form"].errors)
        for field, length in [("name", 51), ("address", 101), ("note", 101)]:
            response = self.client.post(
                "/khach-hang/them/", self.data(**{field: "x" * length})
            )
            self.assertIn(field, response.context["form"].errors)
        self.assertEqual(Customer.objects.count(), 6)

    def test_duplicate_phone_leaks_neither_customer_nor_group(self):
        customer = Customer.objects.get(pk="KH00000001")
        customer.name = "Khách bí mật không được lộ"
        customer.phone = "0987654321"
        customer.group_id = "SITT"
        customer.save()
        for role in ["CH", "BH"]:
            self.login(role)
            response = self.client.post(
                "/khach-hang/them/", self.data(phone=customer.phone)
            )
            self.assertContains(
                response,
                "Số điện thoại phải đủ 10 chữ số và chưa từng tồn tại trên hệ thống",
            )
            self.assertNotContains(response, customer.name)
            self.assertNotContains(response, "Khách sỉ thân thiết")
            if role == "BH":
                self.assertNotContains(response, customer.phone)
                self.assertEqual(response.context["form"].data["phone"], "")
                self.assertNotIn("phone", response.context["form"].cleaned_data)

    def test_staff_add_error_and_drafts_never_return_typed_phone(self):
        self.login("BH")
        response = self.client.post("/khach-hang/them/", self.data(name=""))
        self.assertNotContains(response, self.data()["phone"])
        with patch("customers.services.create_customer", side_effect=DatabaseError):
            response = self.client.post("/khach-hang/them/", self.data())
        self.assertEqual(response.status_code, 503)
        self.assertNotContains(response, self.data()["phone"], status_code=503)
        self.assertEqual(
            self.client.post(
                "/nhap/customer-add/",
                json.dumps(self.data()),
                content_type="application/json",
            ).status_code,
            400,
        )

    def test_create_rollback_and_duplicate_race(self):
        self.login()
        with patch(
            "customers.services.Draft.objects.filter", side_effect=DatabaseError
        ):
            response = self.client.post("/khach-hang/them/", self.data())
        self.assertEqual(response.status_code, 503)
        self.assertFalse(Customer.objects.filter(phone=self.data()["phone"]).exists())
        existing = Customer.objects.first()
        original_name = existing.name
        with patch(
            "customers.forms.CustomerForm.clean_phone", return_value=existing.phone
        ):
            response = self.client.post(
                "/khach-hang/them/", self.data(phone=existing.phone)
            )
        self.assertEqual(response.status_code, 200)
        existing.refresh_from_db()
        self.assertEqual(existing.name, original_name)

    def test_owner_edit_own_phone_duplicate_exclusion_and_group_immutable(self):
        self.login()
        customer = Customer.objects.get(pk="KH00000001")
        response = self.client.post(
            "/khach-hang/KH00000001/sua/",
            self.data(phone=customer.phone, group="SITT"),
            follow=True,
        )
        self.assertContains(response, "Cập nhật thông tin khách hàng thành công")
        customer.refresh_from_db()
        self.assertEqual(customer.group_id, "LE")
        other = Customer.objects.get(pk="KH00000002")
        response = self.client.post(
            "/khach-hang/KH00000001/sua/", self.data(phone=other.phone)
        )
        self.assertContains(response, "Số điện thoại này đã tồn tại")
        customer.refresh_from_db()
        self.assertNotEqual(customer.phone, other.phone)

    def test_staff_cannot_forge_phone_group_or_totals_on_edit(self):
        self.login("BH")
        customer = Customer.objects.get(pk="KH00000001")
        phone, group = customer.phone, customer.group_id
        data = self.data(
            phone="0999999999", group="SITT", total_revenue="9999999", total_orders=99
        )
        with CaptureQueriesContext(connection) as captured:
            response = self.client.post(
                "/khach-hang/KH00000001/sua/", data, follow=True
            )
        self.assertNotContains(response, phone)
        self.assertNotContains(response, data["phone"])
        customer.refresh_from_db()
        self.assertEqual((customer.phone, customer.group_id), (phone, group))
        self.assertEqual(customer.name, data["name"])
        for query in captured:
            if "customers_customer" in query["sql"]:
                self.assertNotIn('"phone"', query["sql"])
            self.assertNotIn("orders_order", query["sql"])

    def test_edit_checks_fresh_role_and_invalid_name(self):
        self.login()
        self.client.get("/khach-hang/KH00000001/sua/")
        User.objects.filter(pk=self.user.pk).update(role_id="KHO")
        self.assertEqual(
            self.client.post("/khach-hang/KH00000001/sua/", self.data()).status_code,
            403,
        )
        self.login("BH")
        response = self.client.post("/khach-hang/KH00000001/sua/", self.data(name=""))
        self.assertContains(response, "Không được để trống")
        self.assertNotIn("phone", response.context["form"].fields)

    def test_group_current_is_disabled_and_same_post_no_change(self):
        self.login()
        response = self.client.get("/khach-hang/KH00000001/phan-loai/")
        self.assertTrue(response.context["same_group"])
        self.assertContains(response, "disabled")
        with CaptureQueriesContext(connection) as queries:
            response = self.client.post(
                "/khach-hang/KH00000001/phan-loai/", {"group": "LE"}
            )
        self.assertEqual(response.status_code, 302)
        self.assertFalse(any(query["sql"].startswith("UPDATE") for query in queries))

    def test_group_change_keeps_old_order_price_and_group_snapshots(self):
        self.login()
        customer = Customer.objects.get(pk="KH00000001")
        old_order = self.order(customer, total=9999)
        item = OrderItem.objects.create(
            order=old_order,
            product_id="CA001",
            quantity=1,
            sale_price=9999,
            cost_price_at_sale=8888,
            subtotal=9999,
        )
        old_order_data = Order.objects.values().get(pk=old_order.pk)
        old_item_data = OrderItem.objects.values().get(pk=item.pk)
        response = self.client.post(
            "/khach-hang/KH00000001/phan-loai/", {"group": "SITT"}, follow=True
        )
        self.assertContains(response, "Thay đổi phân loại khách hàng thành công")
        customer.refresh_from_db()
        self.assertEqual(customer.group_id, "SITT")
        self.assertEqual(Order.objects.values().get(pk=old_order.pk), old_order_data)
        self.assertEqual(OrderItem.objects.values().get(pk=item.pk), old_item_data)
        new_order = self.order(customer)
        self.assertEqual(new_order.customer_group_id, "SITT")
        self.assertEqual(new_order.customer_group_name, "Khách sỉ thân thiết")

    def test_group_cancel_invalid_and_failure_keep_current(self):
        self.login()
        self.client.post(
            "/khach-hang/KH00000001/phan-loai/", {"action": "cancel", "group": "SI"}
        )
        response = self.client.post(
            "/khach-hang/KH00000001/phan-loai/", {"group": "FAKE"}
        )
        self.assertContains(response, "Phân loại không hợp lệ")
        with patch("customers.services.change_group", side_effect=DatabaseError):
            response = self.client.post(
                "/khach-hang/KH00000001/phan-loai/", {"group": "SI"}
            )
        self.assertContains(response, "Thay đổi phân loại thất bại!", status_code=503)
        self.assertEqual(Customer.objects.get(pk="KH00000001").group_id, "LE")

    def test_database_failures_and_missing_customer(self):
        self.login()
        with patch("customers.views.list_context", side_effect=DatabaseError):
            self.assertContains(
                self.client.get("/khach-hang/"), "Có lỗi xảy ra!", status_code=503
            )
        with patch("customers.views.customer_data", side_effect=DatabaseError):
            self.assertEqual(
                self.client.get("/khach-hang/KH00000001/").status_code, 503
            )
        with patch("customers.services.update_customer", side_effect=DatabaseError):
            self.assertEqual(
                self.client.post(
                    "/khach-hang/KH00000001/sua/", self.data()
                ).status_code,
                503,
            )
        for path in [
            "/khach-hang/MISSING/",
            "/khach-hang/MISSING/sua/",
            "/khach-hang/MISSING/phan-loai/",
        ]:
            self.assertEqual(self.client.get(path).status_code, 404)

    def test_cancel_draft_isolation_and_role_downgrade_filters_private_phone(self):
        owner = self.login()
        self.client.post(
            "/nhap/customer-edit-KH00000001/",
            json.dumps(self.data()),
            content_type="application/json",
        )
        self.assertEqual(
            self.client.get("/nhap/customer-edit-KH00000001/").json()["payload"][
                "phone"
            ],
            self.data()["phone"],
        )
        User.objects.filter(pk=owner.pk).update(role_id="BH")
        response = self.client.get("/nhap/customer-edit-KH00000001/")
        self.assertNotContains(response, self.data()["phone"])
        self.assertNotIn("phone", response.json()["payload"])
        self.client.post("/khach-hang/huy/", {"code": "KH00000001"})
        self.assertFalse(Draft.objects.filter(user=owner).exists())
        self.assertEqual(Customer.objects.count(), 6)

    def test_csrf_all_writes(self):
        self.login()
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        for path in [
            "/khach-hang/them/",
            "/khach-hang/KH00000001/sua/",
            "/khach-hang/KH00000001/phan-loai/",
            "/khach-hang/huy/",
        ]:
            self.assertEqual(client.post(path, self.data()).status_code, 403)
