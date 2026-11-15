import json
from io import StringIO
from unittest.mock import patch
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import DatabaseError, IntegrityError, transaction
from django.test import Client, TestCase
from accounts.models import Role, User
from catalog.models import Product, PriceHistory
from customers.models import Customer, CustomerGroup
from inventory.models import Stock, StockHistory
from orders.models import Order, OrderItem
from core.models import AuditLog, Draft
from core.navigation import FEATURES, home_features


class FoundationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())

    def sign_in(self, role="BH"):
        user = User.objects.get(role_id=role)
        self.client.force_login(user)
        return user

    def test_login_default_and_empty_errors(self):
        response = self.client.get("/dang-nhap/")
        self.assertContains(response, "Nhập số điện thoại")
        response = self.client.post("/dang-nhap/", {})
        self.assertContains(response, "Không được để trống", count=2)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_invalid_and_inactive_share_same_error(self):
        user = User.objects.get(pk="0900000002")
        user.is_active = False
        user.save()
        for phone, password in [
            ("0900000001", "wrong"),
            ("0999999999", "wrong"),
            ("0900000002", "Demo@12345"),
            ("not-a-phone", "wrong"),
        ]:
            response = self.client.post(
                "/dang-nhap/", {"phone": phone, "password": password}
            )
            self.assertContains(response, "Tên đăng nhập hoặc mật khẩu không đúng")
            self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_success_and_password_hash(self):
        for role in [Role.OWNER, Role.SALES, Role.WAREHOUSE]:
            user = User.objects.get(role_id=role)
            self.assertNotEqual(user.password, "Demo@12345")
            self.assertTrue(user.check_password("Demo@12345"))
            response = self.client.post(
                "/dang-nhap/", {"phone": user.phone, "password": "Demo@12345"}
            )
            self.assertRedirects(response, "/")
            self.client.logout()

    def test_home_feature_order_for_each_role(self):
        self.assertEqual([item['key'] for item in home_features('BH')], [
            'stock', 'orders', 'customer-add', 'customer-search', 'customer-edit', 'products',
        ])
        from core.navigation import menu_features
        self.assertEqual(len([item for item in menu_features('BH') if item['key'] == 'products']), 1)
        for role, count in [("CH", 7), ("BH", 6), ("KHO", 1)]:
            self.sign_in(role)
            response = self.client.get("/")
            self.assertEqual(len(response.context["features"]), count)
            offsets = [
                response.content.decode().index(item["label"])
                for item in home_features(role)
            ]
            self.assertEqual(offsets, sorted(offsets))

    def test_all_feature_permissions_matrix(self):
        for role in ["CH", "BH", "KHO"]:
            self.sign_in(role)
            for key, _, _, allowed in FEATURES:
                response = self.client.get(f"/chuc-nang/{key}/")
                self.assertEqual(
                    response.status_code,
                    (
                        (
                            302
                            if key
                            in (
                                "products",
                                "accounts",
                                "customers",
                                "customer-add",
                                "stock",
                                "inventory",
                                "orders",
                                "reports",
                                "customer-search",
                                "customer-edit",
                            )
                            else 200
                        )
                        if role in allowed
                        else 403
                    ),
                    (role, key),
                )
                if role in allowed and key not in (
                    "products",
                    "accounts",
                    "customers",
                    "customer-add",
                    "stock",
                    "inventory",
                    "orders",
                    "reports",
                    "customer-search",
                    "customer-edit",
                ):
                    self.assertContains(response, "Đang phát triển")

    def test_anonymous_is_redirected(self):
        for path in ["/", "/dang-xuat/", "/chuc-nang/reports/", "/nhap/orders/"]:
            self.assertEqual(self.client.get(path).status_code, 302)

    def test_inactive_session_is_rejected(self):
        user = self.sign_in()
        user.is_active = False
        user.save()
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_staff_pages_do_not_query_or_expose_business_data(self):
        customer = Customer.objects.first()
        customer.phone = "0987654321"
        customer.save()
        Product.objects.filter(pk="CA001").update(cost_price=987654321)
        for role in ["BH", "KHO"]:
            self.sign_in(role)
            with self.assertNumQueries(
                3
            ):  # session, user, role; no customer/product/order fetch
                response = self.client.get("/")
            body = response.content.decode()
            for secret in [
                "0987654321",
                "987654321",
                "cost_price",
                "tongTien",
                "total_revenue",
            ]:
                self.assertNotIn(secret, body)
            for context in response.context:
                self.assertNotIn("customers", context.flatten())
                self.assertNotIn("products", context.flatten())

    def test_logout_get_cancel_and_confirm(self):
        user = self.sign_in()
        response = self.client.get("/dang-xuat/")
        self.assertContains(response, "Bạn có chắc muốn đăng xuất?")
        self.assertEqual(AuditLog.objects.count(), 0)
        self.assertIn("_auth_user_id", self.client.session)
        self.client.post("/dang-xuat/", {"action": "cancel"})
        self.assertIn("_auth_user_id", self.client.session)
        response = self.client.post("/dang-xuat/", {"action": "confirm"})
        self.assertRedirects(response, "/dang-nhap/")
        self.assertNotIn("_auth_user_id", self.client.session)
        log = AuditLog.objects.get()
        self.assertEqual((log.actor, log.action), (user, "logout"))
        self.assertIsNotNone(log.created_at)

    def test_logout_failure_keeps_session(self):
        self.sign_in("CH")
        with patch("accounts.views.AuditLog.objects.create", side_effect=DatabaseError):
            response = self.client.post("/dang-xuat/", {"action": "confirm"})
        self.assertEqual(response.status_code, 503)
        self.assertContains(response, "Có lỗi xảy ra", status_code=503)
        self.assertIn("_auth_user_id", self.client.session)
        self.assertFalse(AuditLog.objects.exists())

    def test_csrf_for_auth_and_draft_mutations(self):
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post("/dang-nhap/", {}).status_code, 403)
        client.force_login(User.objects.get(role_id="BH"))
        for path, data in [
            ("/dang-xuat/", {"action": "confirm"}),
            ("/nhap/orders/", {}),
        ]:
            self.assertEqual(client.post(path, data).status_code, 403)

    def test_session_backend_failure_rolls_back_logout_audit(self):
        self.sign_in("CH")
        with patch("accounts.views.logout", side_effect=DatabaseError):
            response = self.client.post("/dang-xuat/", {"action": "confirm"})
        self.assertEqual(response.status_code, 503)
        self.assertFalse(AuditLog.objects.exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_draft_survives_logout_and_is_isolated(self):
        user = self.sign_in()
        payload = {"customer_code": "KH00000001", "cart": '{"MUC02":"2.5"}'}
        self.assertEqual(
            self.client.post(
                "/nhap/orders/", json.dumps(payload), content_type="application/json"
            ).status_code,
            200,
        )
        self.assertContains(
            self.client.get("/dang-xuat/"), "Dữ liệu đang nhập đã được lưu nháp"
        )
        self.client.post("/dang-xuat/", {"action": "confirm"})
        self.client.force_login(user)
        self.assertEqual(self.client.get("/nhap/orders/").json()["payload"], payload)
        self.sign_in("CH")
        self.assertEqual(self.client.get("/nhap/orders/").json()["payload"], {})
        self.assertEqual(Draft.objects.count(), 1)

    def test_draft_validation_and_permissions(self):
        self.sign_in()
        for payload in [
            "not json",
            "[]",
            '{"password":"secret"}',
            '{"cost_price":123}',
            '{"phone":"0987654321"}',
            '{"quantity":{}}',
        ]:
            self.assertEqual(
                self.client.post(
                    "/nhap/orders/", payload, content_type="application/json"
                ).status_code,
                400,
            )
        self.assertEqual(
            self.client.post(
                "/nhap/reports/", "{}", content_type="application/json"
            ).status_code,
            403,
        )
        self.assertEqual(self.client.get("/nhap/not-a-form/").status_code, 404)
        self.assertFalse(Draft.objects.exists())

    def test_seed_idempotent_preserves_existing_password(self):
        user = User.objects.get(role_id="BH")
        user.set_password("Changed@12345")
        user.save()
        for _ in range(2):
            call_command("seed_demo", stdout=StringIO())
        self.assertEqual(
            (
                Role.objects.count(),
                User.objects.count(),
                CustomerGroup.objects.count(),
                Customer.objects.count(),
                Product.objects.count(),
                Stock.objects.count(),
            ),
            (3, 3, 4, 6, 10, 10),
        )
        user.refresh_from_db()
        self.assertTrue(user.check_password("Changed@12345"))

    def test_bootstrap_does_not_seed_demo(self):
        with patch.dict('os.environ', {'OWNER_PHONE':'0900000001', 'OWNER_PASSWORD':'Unused-existing-owner@123'}):
            call_command("bootstrap_prod", stdout=StringIO())
        self.assertEqual(User.objects.count(), 3)

    def test_model_validation_and_database_constraints(self):
        product = Product.objects.get(pk="CA001")
        for field, value in [
            ("cost_price", 0),
            ("wholesale_threshold", 1),
            ("code", "BADCODE"),
        ]:
            original = getattr(product, field)
            setattr(product, field, value)
            with self.assertRaises(ValidationError):
                product.full_clean()
            setattr(product, field, original)
        with self.assertRaises(ValidationError):
            User.objects.create_user("123", "password", role_id="CH")
        for model, lookup, updates in [
            (Product, {"pk": "CA001"}, {"cost_price": -1}),
            (Stock, {"pk": "CA001"}, {"quantity": -1}),
        ]:
            with self.assertRaises(IntegrityError), transaction.atomic():
                model.objects.filter(**lookup).update(**updates)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Product.objects.filter(pk="CA002").update(
                name=product.name.replace("C", "c")
            )

    def test_soft_delete_accounts_and_products(self):
        user = User.objects.get(role_id="BH")
        user.delete()
        self.assertTrue(User.objects.filter(pk=user.pk, is_active=False).exists())
        product = Product.objects.get(pk="CA001")
        product.delete()
        product.refresh_from_db()
        self.assertEqual(product.status, "Ngừng kinh doanh")
        self.assertTrue(Stock.objects.filter(product=product).exists())

    def test_order_snapshot_fields_and_code_validation(self):
        order = Order(
            code="DH00130",
            total=0,
            customer=Customer.objects.first(),
            customer_group_id="LE",
            customer_group_name="Khách lẻ",
            created_by_id="0900000002",
        )
        order.full_clean()
        order.save()
        customer = order.customer
        customer.group_id = "SI"
        customer.save()
        order.refresh_from_db()
        self.assertEqual(order.customer_group_id, "LE")
        order.code = "DH130"
        with self.assertRaises(ValidationError):
            order.full_clean()

    def test_identifier_allocation_skips_existing_codes(self):
        self.assertEqual(Product.allocate_code("CA"), "CA004")
        self.assertEqual(Product.allocate_code("CA"), "CA005")
        self.assertEqual(Product.allocate_code("MUC"), "MUC07")
        self.assertEqual(Order.allocate_code(), "DH00001")
        self.assertEqual(Order.allocate_code(), "DH00002")
        with self.assertRaises(ValueError):
            Product.allocate_code("TOOLONG")

    def test_history_identifiers_and_unicode_product_uniqueness(self):
        product = Product.objects.get(pk="CA001")
        actor = User.objects.get(role_id="CH")
        history = PriceHistory.objects.create(
            product=product, actor=actor, change="name", old_value="a", new_value="b"
        )
        self.assertEqual(history.pk, "000001")
        stock_history = StockHistory.objects.create(
            stock=product.stock, quantity=1, before=1, after=2, kind="Nhập", actor=actor
        )
        self.assertEqual(stock_history.pk, "000001")
        other = Product.objects.get(pk="CA002")
        other.name = product.name.upper()
        with self.assertRaises(ValidationError):
            other.full_clean()
        with self.assertRaises(IntegrityError), transaction.atomic():
            other.save()
        order = Order.objects.create(
            code=Order.allocate_code(),
            total=1,
            customer=Customer.objects.first(),
            customer_group_id="LE",
            customer_group_name="Khách lẻ",
            created_by=actor,
        )
        item = OrderItem.objects.create(
            order=order,
            product=product,
            quantity=1,
            sale_price=1,
            cost_price_at_sale=1,
            subtotal=1,
        )
        self.assertEqual(item.pk, "CT00000001")


class ProductionBootstrapTests(TestCase):
    def test_clean_bootstrap_only_reference_data(self):
        with patch.dict(
            "os.environ", {"OWNER_PHONE": "0900000019", "OWNER_PASSWORD": "Test-only-owner@76543"}
        ):
            call_command("bootstrap_prod", stdout=StringIO())
            call_command("bootstrap_prod", stdout=StringIO())
        self.assertEqual(Role.objects.count(), 3)
        self.assertEqual(CustomerGroup.objects.count(), 4)
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(Product.objects.count(), 0)
