import json
import unicodedata
from datetime import timedelta
from io import StringIO
from unittest.mock import patch
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import DatabaseError, IntegrityError, connection
from django.test import Client, TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone
from accounts.models import User
from core.models import AuditLog, Draft
from customers.models import Customer
from inventory.models import Stock
from orders.models import Order, OrderItem
from .models import Product, PriceHistory
from . import services


class ProductTests(TestCase):
    def test_product_unit_display_kg_does_not_change_stored_value(self):
        from .forms import ProductForm
        for value in ['kg', 'Kg', 'KG']:
            form = ProductForm({'unit': value})
            self.assertIn('value="Kg"', str(form['unit']))
            form.is_valid()
            self.assertEqual(form.cleaned_data['unit'], 'kg')
        self.assertIn('value="Kg"', str(ProductForm()['unit']))
        self.assertIn('value="gói"', str(ProductForm({'unit': 'gói'})['unit']))
        self.assertFalse(ProductForm().fields['unit'].disabled)

    def test_prices_are_grouped_in_error_html_and_saved_as_decimal(self):
        self.login()
        data, code = self.add_data(cost_price='150000', retail_price='200000', wholesale_price='180000',
                                   loyal_retail_price='', loyal_wholesale_price='')
        before = Product.objects.count()
        response = self.client.post('/san-pham/them/', data)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(set(response.context['form'].errors), {'loyal_retail_price', 'loyal_wholesale_price'})
        self.assertContains(response, 'value="200.000"')
        self.assertEqual(Product.objects.count(), before)
        data.update(loyal_retail_price='190.000', loyal_wholesale_price='170.000')
        self.assertEqual(self.client.post('/san-pham/them/', data).status_code, 302)
        product = Product.objects.get(pk=code)
        self.assertEqual(product.retail_price, 200000)
        self.assertEqual(product.loyal_retail_price, 190000)
        self.assertEqual(product.loyal_wholesale_price, 170000)

    def test_money_widgets_and_validation_preserve_amount(self):
        from .forms import ProductForm, PRICE_FIELDS
        form = ProductForm()
        for name in PRICE_FIELDS:
            self.assertIn('data-money', form.fields[name].widget.attrs)
        self.assertNotIn('data-money', form.fields['wholesale_threshold'].widget.attrs)
        for value in ['230000', '230.000']:
            self.assertEqual(form.fields['cost_price'].clean(value), 230000)
        for value in ['', '0', '-10', 'abc', '1.5', '1,5', '1000000000']:
            with self.assertRaises(ValidationError):
                form.fields['cost_price'].clean(value)

    def test_exhausted_product_codes_preserve_form_instead_of_500(self):
        self.login()
        data, _ = self.add_data(name='Mực hết mã')
        before = Product.objects.count()
        with patch('catalog.views.reserve_code', side_effect=ValueError('Đã hết mã khả dụng')):
            response = self.client.post('/san-pham/them/', data)
        self.assertContains(response, 'Có lỗi xảy ra!', status_code=503)
        self.assertContains(response, 'Mực hết mã', status_code=503)
        self.assertEqual(Product.objects.count(), before)

    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", stdout=StringIO())

    def login(self, role="CH"):
        self.user = User.objects.get(role_id=role)
        self.client.force_login(self.user)
        return self.user

    def add_data(self, **overrides):
        page = self.client.get("/san-pham/them/")
        data = {
            "code_token": page.context["code_token"],
            "code": "EVIL1",
            "name": "Cá chỉ vàng mới",
            "unit": "Kg",
            "wholesale_threshold": "10",
            "cost_price": "230.000",
            "retail_price": "280000",
            "wholesale_price": "260.000",
            "loyal_retail_price": "270.000",
            "loyal_wholesale_price": "250.000",
        }
        data.update(overrides)
        reservation = self.client.post('/san-pham/cap-ma/', json.dumps({'name': data['name']}), content_type='application/json')
        if reservation.status_code == 200:
            data['code_token'] = reservation.json()['code_token']
            code = reservation.json()['code']
        else:
            code = ''
        return data, code

    def test_codes_follow_name_and_are_only_reserved_after_name_entry(self):
        self.login()
        response = self.client.get('/san-pham/them/')
        self.assertEqual(response.context['code'], '')
        for name, prefix in [('Cá mập', 'CA'), ('mực khô', 'MUC'), ('Tôm khô', 'TOM'), ('Ruốc khô', 'RUO')]:
            result = self.client.post('/san-pham/cap-ma/', json.dumps({'name': name}), content_type='application/json').json()
            self.assertRegex(result['code'], '^'+prefix+r'[0-9]{'+str(5-len(prefix))+r'}$')
            again = self.client.post('/san-pham/cap-ma/', json.dumps({'name': name, 'code_token': result['code_token']}), content_type='application/json').json()
            self.assertEqual(result['code'], again['code'])
        data, _ = self.add_data()
        data['name'] = 'Mực mới theo tên'
        self.assertEqual(self.client.post('/san-pham/them/', data).status_code, 302)
        self.assertTrue(Product.objects.get(name=data['name']).code.startswith('MU'))

    def test_code_api_rejects_staff_csrf_and_bad_data(self):
        for role in ['BH', 'KHO']:
            self.login(role)
            self.assertEqual(self.client.post('/san-pham/cap-ma/', '{}', content_type='application/json').status_code, 403)
        self.login()
        secure = Client(enforce_csrf_checks=True)
        secure.force_login(self.user)
        self.assertEqual(secure.post('/san-pham/cap-ma/', '{}', content_type='application/json').status_code, 403)
        for body in ['[]', 'not-json', '{"name":123}']:
            self.assertEqual(self.client.post('/san-pham/cap-ma/', body, content_type='application/json').status_code, 400)

    def edit_data(self, **overrides):
        product = Product.objects.get(pk="CA001")
        data = {
            key: str(getattr(product, key))
            for key in (
                "name",
                "unit",
                "cost_price",
                "retail_price",
                "wholesale_price",
                "loyal_retail_price",
                "loyal_wholesale_price",
            )
        }
        data.update(overrides)
        return data

    def pending_order(self, status="Đang xử lý"):
        order = Order.objects.create(
            code=Order.allocate_code(),
            total=1,
            customer=Customer.objects.first(),
            customer_group_id="LE",
            customer_group_name="Khách lẻ",
            created_by=self.user,
            status=status,
        )
        return OrderItem.objects.create(
            order=order,
            product_id="CA001",
            quantity=1,
            sale_price=1,
            cost_price_at_sale=1,
            subtotal=1,
        )

    def test_permissions_for_every_endpoint_and_method(self):
        for role in ["CH", "BH", "KHO"]:
            self.login(role)
            for path in ["/san-pham/", "/san-pham/CA001/"]:
                self.assertEqual(
                    self.client.get(path).status_code, 403 if role == "KHO" else 200
                )
            for path in [
                "/san-pham/them/",
                "/san-pham/CA001/sua/",
                "/san-pham/CA001/xoa/",
            ]:
                for method in ["get", "post"]:
                    if role != "CH":
                        self.assertEqual(
                            getattr(self.client, method)(path).status_code, 403
                        )
        self.client.logout()
        self.assertEqual(self.client.get("/san-pham/").status_code, 302)

    def test_sales_context_response_and_sql_never_include_cost(self):
        self.login("BH")
        Product.objects.filter(pk="CA001").update(cost_price=987654321)
        for path in ["/san-pham/", "/san-pham/CA001/"]:
            with CaptureQueriesContext(connection) as queries:
                response = self.client.get(path)
            for secret in [
                "Giá nhập",
                "cost_price",
                "987654321",
                "987.654.321",
                ">Sửa<",
                ">Xóa<",
                "+ Thêm sản phẩm",
            ]:
                self.assertNotContains(response, secret)
            for context in response.context:
                for key, value in context.flatten().items():
                    self.assertNotIsInstance(value, Product)
                    self.assertNotEqual(key, "cost_price")
            for query in queries:
                if "catalog_product" in query["sql"]:
                    self.assertNotIn("cost_price", query["sql"])
        self.assertContains(self.client.get("/san-pham/CA001/"), "Giá bán sỉ")

    def test_owner_detail_and_format(self):
        self.login()
        self.assertContains(self.client.get("/san-pham/CA001/"), "130.000 VNĐ")

    def test_unicode_search_pagination_newest_first_and_read_only(self):
        self.login()
        Product.objects.filter(pk="CA001").update(
            created_at=timezone.now() + timedelta(days=1)
        )
        before = Product.objects.values().get(pk="CA001")
        response = self.client.get("/san-pham/")
        self.assertEqual(response.context["products"][0]["code"], "CA001")
        self.assertEqual(len(response.context["products"]), 4)
        response = self.client.get(
            "/san-pham/", {"q": unicodedata.normalize("NFD", "CÁ ĐÉT")}
        )
        self.assertEqual(len(response.context["products"]), 2)
        self.assertEqual(response.context["page_obj"].paginator.num_pages, 1)
        self.assertNotContains(response, 'aria-label="Phân trang"')
        response = self.client.get("/san-pham/", {"q": "MỰC", "page": 2})
        self.assertEqual(response.context["page_obj"].number, 2)
        self.assertContains(response, "q=M%E1%BB%B0C")
        self.client.get("/san-pham/CA001/")
        self.assertEqual(Product.objects.values().get(pk="CA001"), before)
        self.assertFalse(PriceHistory.objects.exists())

    def test_no_matches_and_empty_search(self):
        self.login()
        response = self.client.get("/san-pham/", {"q": "xyz"})
        self.assertContains(response, "Không tìm thấy sản phẩm phù hợp!")
        self.assertEqual(response.context["products"], [])
        self.assertFalse(
            self.client.get("/san-pham/", {"q": "   "}).context["searching"]
        )

    def test_many_pages_keep_three_number_links(self):
        self.login()
        for i in range(20):
            Product.objects.create(code=f'HH{i:03}', name=f'Hàng mẫu {i}', unit='kg', cost_price=1, retail_price=2, wholesale_price=2, loyal_retail_price=2, loyal_wholesale_price=2, wholesale_threshold=2)
        response = self.client.get('/san-pham/', {'page': 5})
        self.assertEqual(list(response.context['page_numbers']), [4, 5, 6])
        self.assertEqual(response.context['page_obj'].paginator.num_pages, 8)

    def test_stock_integrity_failure_is_not_reported_as_duplicate_name(self):
        self.login()
        data, code = self.add_data()
        with patch('catalog.services.Stock.objects.create', side_effect=IntegrityError):
            response = self.client.post('/san-pham/them/', data)
        self.assertContains(response, 'Có lỗi xảy ra!', status_code=503)
        self.assertNotContains(response, 'Tên sản phẩm đã tồn tại', status_code=503)
        self.assertFalse(Product.objects.filter(pk=code).exists())

    def test_add_creates_stock_and_ignores_forged_code_status(self):
        self.login()
        data, code = self.add_data(status="Ngừng kinh doanh", quantity="999")
        response = self.client.post("/san-pham/them/", data)
        self.assertRedirects(response, "/san-pham/", fetch_redirect_response=False)
        product = Product.objects.get(pk=code)
        self.assertEqual(product.status, "Đang kinh doanh")
        self.assertEqual(product.cost_price, 230000)
        self.assertEqual(product.unit, "kg")
        self.assertEqual(product.stock.quantity, 0)
        self.assertEqual(product.stock.code, code)
        self.assertFalse(Product.objects.filter(pk="EVIL1").exists())
        self.assertContains(self.client.get("/san-pham/"), "Thêm sản phẩm thành công!")

    def test_add_empty_fields_and_preserves_code(self):
        self.login()
        data, code = self.add_data()
        for key in list(data):
            if key not in ["code_token", "code"]:
                data[key] = ""
        response = self.client.post("/san-pham/them/", data)
        self.assertContains(response, "Không được để trống", count=8)
        self.assertEqual(response.context["code"], code)
        self.assertEqual(Product.objects.count(), 10)

    def test_new_product_defaults_to_kg_and_accepts_custom_unit(self):
        self.login()
        response = self.client.get('/san-pham/them/')
        self.assertFalse(response.context['form'].fields['unit'].disabled)
        self.assertEqual(response.context['form']['unit'].value(), 'kg')
        data, code = self.add_data()
        data['unit'] = 'thùng'
        self.assertEqual(self.client.post('/san-pham/them/', data).status_code, 302)
        self.assertEqual(Product.objects.get(pk=code).unit, 'thùng')

    def test_edit_unit_is_editable_and_grouped_price_remains_numeric(self):
        self.login()
        response = self.client.get('/san-pham/CA001/sua/')
        unit = response.context['form']['unit']
        self.assertEqual(unit.value(), 'kg')
        self.assertFalse(unit.field.disabled)
        self.assertNotIn('readonly', unit.field.widget.attrs)
        self.assertIn('data-draft-field', unit.field.widget.attrs)
        response = self.client.post('/san-pham/CA001/sua/', self.edit_data(unit='thùng', retail_price='200.000'))
        self.assertEqual(response.status_code, 302)
        product = Product.objects.get(pk='CA001')
        self.assertEqual(product.unit, 'thùng')
        self.assertEqual(product.retail_price, 200000)

    def test_invalid_money_and_threshold(self):
        self.login()
        for invalid in ["abc", "0", "-1", "1.5", "1,50", "1000000000"]:
            data, code = self.add_data(cost_price=invalid, wholesale_threshold="1")
            response = self.client.post("/san-pham/them/", data)
            self.assertIn("cost_price", response.context["form"].errors)
            self.assertContains(response, "Số lượng đạt mức sỉ phải lớn hơn 1")
            self.assertFalse(Product.objects.filter(pk=code).exists())

    def test_duplicate_names_and_lengths(self):
        self.login()
        for name in ["CÁ ĐÉT NGUYÊN ĐẦU", "a" * 101]:
            data, _ = self.add_data(name=name)
            response = self.client.post("/san-pham/them/", data)
            self.assertIn("name", response.context["form"].errors)
        Product.objects.get(pk="CA001").delete()
        data, _ = self.add_data(name="Cá Đét nguyên đầu")
        self.assertContains(
            self.client.post("/san-pham/them/", data), "Tên sản phẩm đã tồn tại"
        )

    def test_code_reservations_two_tabs_and_tampering(self):
        self.login()
        data1, code1 = self.add_data(name="Một")
        data2, code2 = self.add_data(name="Hai")
        self.assertNotEqual(code1, code2)
        self.assertEqual(self.client.post("/san-pham/them/", data1).status_code, 302)
        self.assertEqual(self.client.post("/san-pham/them/", data2).status_code, 302)
        data2["code_token"] += "tampered"
        self.assertEqual(self.client.post("/san-pham/them/", data2).status_code, 400)
        other = User.objects.create_user("0900000004", "test", role_id="CH")
        self.client.force_login(other)
        self.assertEqual(self.client.post("/san-pham/them/", data1).status_code, 400)

    def test_add_stock_error_rolls_back_product_and_preserves_form(self):
        self.login()
        data, code = self.add_data()
        with patch("catalog.services.Stock.objects.create", side_effect=DatabaseError):
            response = self.client.post("/san-pham/them/", data)
        self.assertContains(response, "Có lỗi xảy ra!", status_code=503)
        self.assertEqual(response.context["form"]["name"].value(), data["name"])
        self.assertFalse(Product.objects.filter(pk=code).exists())
        self.assertFalse(Stock.objects.filter(pk=code).exists())

    def test_edit_no_change_no_audit_and_immutable_fields(self):
        self.login()
        response = self.client.get("/san-pham/CA001/sua/")
        self.assertTrue(response.context["unchanged"])
        data = self.edit_data(
            code="MUC99", status="Ngừng kinh doanh", wholesale_threshold="999"
        )
        self.assertEqual(
            self.client.post("/san-pham/CA001/sua/", data).status_code, 200
        )
        product = Product.objects.get(pk="CA001")
        self.assertEqual(product.wholesale_threshold, 10)
        self.assertEqual(product.status, "Đang kinh doanh")
        self.assertFalse(AuditLog.objects.exists())
        self.assertFalse(PriceHistory.objects.exists())

    def test_edit_logs_name_and_price_with_actor_and_time(self):
        self.login()
        data = self.edit_data(name="Cá Đét mới", retail_price="230.000", unit="Thùng")
        self.assertRedirects(
            self.client.post("/san-pham/CA001/sua/", data), "/san-pham/"
        )
        self.assertEqual(PriceHistory.objects.count(), 2)
        price = PriceHistory.objects.get(change="retail_price")
        self.assertEqual(price.actor, self.user)
        self.assertEqual(price.new_value, "230000")
        self.assertIsNotNone(price.created_at)
        audit = AuditLog.objects.get(action="product_update")
        self.assertEqual(audit.actor, self.user)
        self.assertIn("unit", audit.details)
        self.assertEqual(Product.objects.get(pk='CA001').unit, 'Thùng')

    def test_edit_invalid_and_duplicate_excludes_self(self):
        self.login()
        response = self.client.post(
            "/san-pham/CA001/sua/",
            self.edit_data(name="Cá Đét bấm đầu", unit="", cost_price="abc"),
        )
        self.assertEqual(
            set(response.context["form"].errors), {"name", "unit", "cost_price"}
        )
        self.assertFalse(PriceHistory.objects.exists())
        response = self.client.post(
            "/san-pham/CA001/sua/", self.edit_data(retail_price="250000")
        )
        self.assertEqual(response.status_code, 302)

    def test_edit_history_and_audit_failure_roll_back_all_changes(self):
        self.login()
        before = Product.objects.get(pk="CA001").retail_price
        for target in [
            "catalog.services.PriceHistory.objects.create",
            "catalog.services.AuditLog.objects.create",
        ]:
            with patch(target, side_effect=DatabaseError):
                response = self.client.post(
                    "/san-pham/CA001/sua/", self.edit_data(retail_price="300000")
                )
            self.assertEqual(response.status_code, 503)
            self.assertEqual(Product.objects.get(pk="CA001").retail_price, before)
            self.assertFalse(PriceHistory.objects.exists())
            self.assertFalse(AuditLog.objects.exists())

    def test_delete_get_cancel_and_confirm_soft_delete(self):
        self.login()
        self.assertContains(self.client.get("/san-pham/CA001/xoa/"), "Đồng ý")
        self.assertEqual(Product.objects.get(pk="CA001").status, services.ACTIVE)
        self.client.post("/san-pham/CA001/xoa/", {"action": "cancel"})
        self.assertEqual(Product.objects.get(pk="CA001").status, services.ACTIVE)
        self.assertEqual(
            self.client.post("/san-pham/CA001/xoa/", {"action": "confirm"}).status_code,
            302,
        )
        product = Product.objects.get(pk="CA001")
        self.assertEqual(product.status, "Ngừng kinh doanh")
        self.assertIsNotNone(product.deleted_at)
        self.assertTrue(Stock.objects.filter(product=product).exists())
        self.assertNotContains(self.client.get("/san-pham/"), "CA001")
        for path in [
            "/san-pham/CA001/",
            "/san-pham/CA001/sua/",
            "/san-pham/CA001/xoa/",
        ]:
            self.assertEqual(self.client.get(path).status_code, 404)

    def test_pending_order_blocks_get_and_rechecked_on_confirm(self):
        self.login()
        self.client.get("/san-pham/CA001/xoa/")
        item = self.pending_order()
        for method in ["get", "post"]:
            response = getattr(self.client, method)(
                "/san-pham/CA001/xoa/", {"action": "confirm"}
            )
            self.assertContains(response, "Không thể xóa sản phẩm")
        self.assertEqual(Product.objects.get(pk="CA001").status, services.ACTIVE)
        self.assertTrue(OrderItem.objects.filter(pk=item.pk).exists())

    def test_completed_and_deleted_orders_do_not_block_delete(self):
        self.login()
        self.pending_order("Đã hoàn tất")
        self.pending_order("Đã xóa")
        self.assertEqual(
            self.client.post("/san-pham/CA001/xoa/", {"action": "confirm"}).status_code,
            302,
        )
        self.assertEqual(OrderItem.objects.count(), 2)

    def test_list_detail_edit_and_delete_database_errors(self):
        self.login()
        with patch("catalog.views.list_context", side_effect=DatabaseError):
            self.assertContains(
                self.client.get("/san-pham/"), "Có lỗi xảy ra!", status_code=503
            )
        with patch("catalog.views.Product.objects.filter", side_effect=DatabaseError):
            self.assertEqual(self.client.get("/san-pham/CA001/").status_code, 503)
        with patch("catalog.views.Product.objects.get", side_effect=DatabaseError):
            self.assertEqual(self.client.get("/san-pham/CA001/sua/").status_code, 503)
        with patch("catalog.services.delete_product", side_effect=DatabaseError):
            response = self.client.post("/san-pham/CA001/xoa/", {"action": "confirm"})
        self.assertContains(response, "Có lỗi xảy ra!", status_code=503)
        self.assertEqual(Product.objects.get(pk="CA001").status, services.ACTIVE)

    def test_csrf_and_read_only_methods(self):
        self.login()
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        for path in ["/san-pham/them/", "/san-pham/CA001/sua/", "/san-pham/CA001/xoa/"]:
            self.assertEqual(client.post(path, {"action": "confirm"}).status_code, 403)
        self.assertEqual(self.client.post("/san-pham/").status_code, 405)

    def test_product_drafts_owner_only_isolated_and_removed_on_success(self):
        self.login()
        payload = {"name": "Cá nháp", "cost_price": "123000"}
        self.client.post(
            "/nhap/products/", json.dumps(payload), content_type="application/json"
        )
        self.client.post(
            "/nhap/product-edit-CA001/",
            json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(
            self.client.get("/nhap/product-edit-CA001/").json()["payload"], payload
        )
        data, _ = self.add_data()
        self.client.post("/san-pham/them/", data)
        self.assertFalse(
            Draft.objects.filter(user=self.user, form_key="products").exists()
        )
        self.client.post("/san-pham/CA001/sua/", self.edit_data(retail_price="300000"))
        self.assertFalse(
            Draft.objects.filter(user=self.user, form_key="product-edit-CA001").exists()
        )
        for role in ["BH", "KHO"]:
            self.login(role)
            for key in ["products", "product-edit-CA001"]:
                for method in ["get", "post", "delete"]:
                    self.assertEqual(
                        getattr(self.client, method)(f"/nhap/{key}/").status_code, 403
                    )
