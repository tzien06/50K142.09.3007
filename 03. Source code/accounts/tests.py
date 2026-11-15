import json
from io import StringIO
from unittest.mock import patch
from django.core.management import call_command
from django.db import DatabaseError, IntegrityError
from django.test import Client, TestCase
from core.models import AuditLog, Draft
from catalog.models import Product, PriceHistory
from customers.models import Customer
from inventory.models import StockHistory
from orders.models import Order
from .models import User


class EmployeeManagementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())

    def login(self, role="CH"):
        self.user = User.objects.get(role_id=role)
        self.client.force_login(self.user)
        return self.user

    def data(self, **overrides):
        return {
            "phone": "0934567890",
            "password": "Employee@123",
            "full_name": "Phạm Hoàng An",
            "role": "KHO",
            **overrides,
        }

    def test_all_routes_owner_only(self):
        for role in ["BH", "KHO"]:
            self.login(role)
            for path in [
                "/tai-khoan/",
                "/tai-khoan/them/",
                "/tai-khoan/xoa/",
                "/tai-khoan/huy/",
            ]:
                for method in ["get", "post"]:
                    self.assertEqual(
                        getattr(self.client, method)(path).status_code, 403
                    )
            self.assertEqual(self.client.get("/chuc-nang/accounts/").status_code, 403)
        self.client.logout()
        self.assertEqual(self.client.get("/tai-khoan/").status_code, 302)
        self.login()
        self.assertRedirects(self.client.get("/chuc-nang/accounts/"), "/tai-khoan/")

    def test_list_contains_only_active_staff_and_no_password_hashes(self):
        owner = self.login()
        employee = User.objects.get(role_id="BH")
        response = self.client.get("/tai-khoan/")
        self.assertEqual(len(response.context["employees"]), 2)
        self.assertNotContains(response, owner.phone)
        self.assertNotContains(response, employee.password)
        for row in response.context["employees"]:
            self.assertEqual(set(row), {"phone", "full_name", "role_id", "role__name"})
        employee.delete()
        self.assertEqual(len(self.client.get("/tai-khoan/").context["employees"]), 1)

    def test_required_errors_and_invalid_phone(self):
        self.login()
        response = self.client.post("/tai-khoan/them/", {})
        self.assertContains(response, "Không được để trống", count=4)
        for phone in ["123", "abcdefghij", "09123 5678", "12345678901"]:
            response = self.client.post("/tai-khoan/them/", self.data(phone=phone))
            self.assertIn("phone", response.context["form"].errors)
        self.assertEqual(User.objects.count(), 3)

    def test_duplicate_active_and_deleted_phone(self):
        self.login()
        for deleted in [False, True]:
            employee = User.objects.get(role_id="BH")
            if deleted:
                employee.delete()
            response = self.client.post(
                "/tai-khoan/them/", self.data(phone=employee.phone)
            )
            self.assertContains(response, "Tên đăng nhập đã tồn tại")
            self.assertEqual(User.objects.get(pk=employee.pk).is_active, not deleted)

    def test_create_roles_hashed_password_and_no_privilege_injection(self):
        self.login()
        for i, role in enumerate(["BH", "KHO"]):
            data = self.data(
                phone=f"093456789{i}",
                role=role,
                is_staff="true",
                is_superuser="true",
                is_active="false",
            )
            response = self.client.post("/tai-khoan/them/", data, follow=True)
            self.assertContains(response, "Cập nhật thành công!")
            user = User.objects.get(pk=data["phone"])
            self.assertEqual(user.role_id, role)
            self.assertTrue(user.check_password(data["password"]))
            self.assertFalse(user.is_staff)
            self.assertFalse(user.is_superuser)
            self.assertTrue(user.is_active)

    def test_owner_and_unknown_roles_are_rejected(self):
        self.login()
        for role in ["CH", "admin", ""]:
            response = self.client.post("/tai-khoan/them/", self.data(role=role))
            self.assertIn("role", response.context["form"].errors)
        self.assertEqual(User.objects.count(), 3)

    def test_save_failure_keeps_fields_never_echoes_password(self):
        self.login()
        data = self.data()
        with patch("accounts.services.create_employee", side_effect=DatabaseError):
            response = self.client.post("/tai-khoan/them/", data)
        self.assertContains(response, "Có lỗi xảy ra!", status_code=503)
        self.assertContains(response, data["full_name"], status_code=503)
        self.assertNotContains(response, data["password"], status_code=503)
        self.assertFalse(User.objects.filter(pk=data["phone"]).exists())

    def test_failure_after_create_rolls_back_account(self):
        self.login()
        with patch("accounts.services.Draft.objects.filter", side_effect=DatabaseError):
            response = self.client.post("/tai-khoan/them/", self.data())
        self.assertEqual(response.status_code, 503)
        self.assertFalse(User.objects.filter(pk=self.data()["phone"]).exists())

    def test_duplicate_race_has_field_error_and_no_existing_password_change(self):
        self.login()
        existing = User.objects.get(role_id="BH")
        password = existing.password
        with patch(
            "accounts.forms.EmployeeForm.clean_phone", return_value=existing.phone
        ):
            response = self.client.post(
                "/tai-khoan/them/", self.data(phone=existing.phone)
            )
        self.assertContains(response, "Tên đăng nhập đã tồn tại")
        existing.refresh_from_db()
        self.assertEqual(existing.password, password)

    def test_radio_selection_confirmation_and_cancel_are_read_only(self):
        self.login()
        phone = User.objects.get(role_id="BH").phone
        response = self.client.get("/tai-khoan/", {"selected": phone})
        self.assertEqual(response.context["selected"]["phone"], phone)
        self.assertContains(response, "disabled")
        response = self.client.get(
            "/tai-khoan/", {"selected": phone, "action": "delete"}
        )
        self.assertContains(response, "Bạn có chắc muốn xóa tài khoản này ?")
        self.assertContains(response, phone)
        self.assertTrue(User.objects.get(pk=phone).is_active)
        self.client.post("/tai-khoan/xoa/", {"selected": phone, "action": "cancel"})
        self.assertTrue(User.objects.get(pk=phone).is_active)
        self.assertIsNone(self.client.get("/tai-khoan/").context["selected"])
        self.assertContains(
            self.client.get("/tai-khoan/", {"action": "delete"}),
            "Vui lòng chọn tài khoản cần xóa",
        )

    def test_delete_preserves_order_and_history_and_blocks_login_and_existing_session(
        self,
    ):
        owner = self.login()
        employee = User.objects.get(role_id="BH")
        staff_client = Client()
        staff_client.force_login(employee)
        order = Order.objects.create(
            code="DH00130",
            total=1,
            customer=Customer.objects.first(),
            customer_group_id="LE",
            customer_group_name="Khách lẻ",
            created_by=employee,
        )
        price = PriceHistory.objects.create(
            product_id="CA001",
            actor=employee,
            change="name",
            old_value="a",
            new_value="b",
        )
        stock = StockHistory.objects.create(
            stock=Product.objects.get(pk="CA001").stock,
            quantity=1,
            before=0,
            after=1,
            kind="Nhập",
            actor=employee,
        )
        audit = AuditLog.objects.create(actor=employee, action="logout")
        response = self.client.post(
            "/tai-khoan/xoa/",
            {"selected": employee.phone, "action": "confirm"},
            follow=True,
        )
        self.assertContains(response, "Cập nhật thành công!")
        employee.refresh_from_db()
        self.assertFalse(employee.is_active)
        self.assertEqual(employee.deleted_by, owner)
        self.assertIsNotNone(employee.deleted_at)
        self.assertEqual(Order.objects.get(pk=order.pk).created_by, employee)
        self.assertTrue(PriceHistory.objects.filter(pk=price.pk).exists())
        self.assertTrue(StockHistory.objects.filter(pk=stock.pk).exists())
        self.assertTrue(AuditLog.objects.filter(pk=audit.pk).exists())
        self.assertEqual(staff_client.get("/").status_code, 302)
        self.assertFalse(
            staff_client.login(phone=employee.phone, password="Demo@12345")
        )

    def test_cannot_delete_owner_missing_or_already_deleted_account(self):
        owner = self.login()
        employee = User.objects.get(role_id="BH")
        employee.delete()
        for phone in [owner.phone, employee.phone, "0999999999", ""]:
            self.assertEqual(
                self.client.post(
                    "/tai-khoan/xoa/", {"selected": phone, "action": "confirm"}
                ).status_code,
                404,
            )
        self.assertTrue(User.objects.get(pk=owner.pk).is_active)

    def test_delete_database_failure_keeps_employee_active(self):
        self.login()
        employee = User.objects.get(role_id="BH")
        with patch("accounts.services.User.delete", side_effect=DatabaseError):
            response = self.client.post(
                "/tai-khoan/xoa/", {"selected": employee.phone, "action": "confirm"}
            )
        self.assertEqual(response.status_code, 503)
        employee.refresh_from_db()
        self.assertTrue(employee.is_active)
        self.assertIsNone(employee.deleted_by)

    def test_list_database_error_and_csrf(self):
        self.login()
        with patch("accounts.management_views.list_context", side_effect=DatabaseError):
            self.assertContains(
                self.client.get("/tai-khoan/"), "Có lỗi xảy ra!", status_code=503
            )
        secure = Client(enforce_csrf_checks=True)
        secure.force_login(self.user)
        for path in ["/tai-khoan/them/", "/tai-khoan/xoa/", "/tai-khoan/huy/"]:
            self.assertEqual(secure.post(path, {}).status_code, 403)
        self.assertEqual(self.client.get("/tai-khoan/xoa/").status_code, 405)

    def test_cancel_form_and_drafts_exclude_password(self):
        self.login()
        payload = {"phone": "0934567890", "full_name": "Nhân viên nháp", "role": "BH"}
        self.assertEqual(
            self.client.post(
                "/nhap/accounts/", json.dumps(payload), content_type="application/json"
            ).status_code,
            200,
        )
        self.assertEqual(self.client.get("/nhap/accounts/").json()["payload"], payload)
        self.assertEqual(
            self.client.post(
                "/nhap/accounts/",
                json.dumps({**payload, "password": "Secret"}),
                content_type="application/json",
            ).status_code,
            400,
        )
        self.client.post("/tai-khoan/huy/")
        self.assertFalse(Draft.objects.filter(form_key="accounts").exists())
        self.assertFalse(User.objects.filter(pk=payload["phone"]).exists())
        for role in ["BH", "KHO"]:
            self.login(role)
            self.assertEqual(self.client.get("/nhap/accounts/").status_code, 403)
