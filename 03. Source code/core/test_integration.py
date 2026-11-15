"""10D acceptance: HTTP boundaries and integrated stock/order/report flows."""
from decimal import Decimal
from io import BytesIO, StringIO
from unittest.mock import patch
import uuid

from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import connection, DatabaseError
from django.test import Client, TestCase
from django.utils import timezone
from openpyxl import load_workbook

from accounts.models import User
from catalog.models import Product
from customers.models import Customer
from inventory.models import Stock, StockHistory
from inventory.services import receive
from orders.models import Order
from orders import services
from orders.selectors import order_data, products
from reports.services import build_report


class SystemIntegrationTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', stdout=StringIO())
        cls.owner = User.objects.get(pk='0900000001')
        cls.sales = User.objects.get(pk='0900000002')
        cls.warehouse = User.objects.get(pk='0900000003')

    def order(self, actor=None, quantity='2', key=None):
        return services.create_order(actor=actor or self.sales, customer_code='KH00000001',
                                     cart={'MUC02':quantity}, submission_key=key or uuid.uuid4())

    def report(self):
        today = timezone.localdate()
        return build_report({'first':today, 'last':today})

    def test_receive_sell_confirm_and_report_use_snapshots_and_do_not_double_deduct(self):
        self.client.force_login(self.sales)
        stock = Stock.objects.get(product_id='MUC02')
        start = stock.quantity
        receive(code=stock.pk, quantity=Decimal('10'), note='10D integration',
                actor=self.warehouse, expected=start)
        stock.refresh_from_db()
        self.assertEqual(stock.quantity, start + 10)
        self.assertEqual(stock.minimum, Decimal('2'))
        key = uuid.uuid4()
        order = self.order(key=key)
        item = order.items.get()
        expected_total = item.sale_price * 2
        expected_cost = item.cost_price_at_sale * 2
        self.assertEqual(self.report()['revenue'], 0)
        self.assertEqual(self.order(key=key).pk, order.pk)
        self.assertEqual(Order.objects.count(), 1)
        stock.refresh_from_db()
        self.assertEqual(stock.quantity, start + 8)
        with self.assertRaises(PermissionDenied):
            self.order(actor=self.owner, key=key)
        Product.objects.filter(pk='MUC02').update(cost_price=999999)
        response = self.client.post(f'/don-hang/{order.pk}/pay/', {'confirm':'1'})
        self.assertEqual(response.status_code, 302)
        order.refresh_from_db()
        self.assertEqual(order.status, 'Đã hoàn tất')
        self.assertEqual(order.paid_by_id, self.sales.pk)
        self.assertIsNotNone(order.paid_at)
        stock.refresh_from_db()
        self.assertEqual(stock.quantity, start + 8)
        self.assertEqual(StockHistory.objects.count(), 2)
        report = self.report()
        self.assertEqual(report['revenue'], expected_total)
        self.assertEqual(report['cost'], expected_cost)
        self.assertEqual(report['profit'], expected_total - expected_cost)
        repeated = self.client.post(f'/don-hang/{order.pk}/pay/', {'confirm':'1'})
        self.assertEqual(repeated.status_code, 409)
        self.assertEqual(self.report()['revenue'], expected_total)
        self.client.force_login(self.owner)
        export = self.client.get('/bao-cao/excel/', {'period':'custom',
            'start':timezone.localdate().strftime('%d/%m/%Y'), 'end':timezone.localdate().strftime('%d/%m/%Y')})
        self.assertEqual(export.status_code, 200)
        sheet = load_workbook(BytesIO(export.content)).active
        self.assertEqual(sheet.cell(sheet.max_row, 3).value, int(expected_total))
        self.assertEqual(sheet.cell(sheet.max_row, 5).value, int(expected_total - expected_cost))

    def test_cancel_confirmation_soft_delete_returns_stock_exactly_once(self):
        stock = Stock.objects.get(product_id='MUC02')
        start = stock.quantity
        order = self.order()
        self.client.force_login(self.sales)
        response = self.client.post(f'/don-hang/{order.pk}/delete/', {'action':'cancel'})
        self.assertEqual(response.status_code, 302)
        order.refresh_from_db()
        self.assertEqual(order.status, services.PROCESSING)
        stock.refresh_from_db()
        self.assertEqual(stock.quantity, start - 2)
        services.delete_order(actor=self.sales, code=order.pk)
        stock.refresh_from_db()
        self.assertEqual(stock.quantity, start)
        with self.assertRaises(ValidationError):
            services.delete_order(actor=self.sales, code=order.pk)
        self.assertEqual(StockHistory.objects.count(), 2)
        self.assertEqual(self.report()['revenue'], 0)

    def test_insufficient_stock_and_mid_transaction_error_leave_no_partial_order(self):
        stock = Stock.objects.get(product_id='MUC02')
        start = stock.quantity
        with self.assertRaises(ValidationError):
            self.order(quantity=str(start + 1))
        with patch('orders.services.write_lines', side_effect=DatabaseError('integration failure')):
            with self.assertRaises(DatabaseError):
                self.order()
        stock.refresh_from_db()
        self.assertEqual(stock.quantity, start)
        self.assertFalse(Order.objects.exists())
        self.assertFalse(StockHistory.objects.exists())

    def test_all_json_routes_authentication_authorization_and_method_contracts(self):
        order = self.order()
        cases = [
            ('/nhap/orders/', 'get', {}, {'CH','BH'}),
            ('/san-pham/cap-ma/', 'post', {'name':'Cá integration'}, {'CH'}),
            ('/don-hang/khach-hang/', 'get', {'q':'Nguyễn'}, {'CH','BH'}),
            ('/don-hang/tinh-tien/', 'post', {'customer_code':'KH00000001','cart':'{}'}, {'CH','BH'}),
            (f'/don-hang/{order.pk}/tinh-tien/', 'post', {'cart':'{}'}, {'CH','BH'}),
            ('/bao-cao/excel/', 'get', {'period':'month'}, {'CH'}),
        ]
        for url, method, payload, roles in cases:
            with self.subTest(url=url):
                anonymous = getattr(Client(), method)(url, payload)
                self.assertEqual(anonymous.status_code, 302)
                for user in [self.owner,self.sales,self.warehouse]:
                    client = Client();client.force_login(user)
                    if url == '/san-pham/cap-ma/':
                        response = client.post(url, payload, content_type='application/json')
                    else:
                        response = getattr(client, method)(url, payload)
                    self.assertEqual(response.status_code, (400 if url == '/bao-cao/excel/' else 200)
                                     if user.role_id in roles else 403)
                    if user.role_id in roles:
                        self.assertTrue(response['Content-Type'].startswith('application/json'))
                        wrong = client.put(url)
                        self.assertEqual(wrong.status_code, 405)

    def test_json_validation_privacy_errors_and_csrf(self):
        order = self.order()
        self.client.force_login(self.sales)
        for value in ['{', '[]', '{"MUC02":"0"}', '{"MUC02":true}']:
            response = self.client.post('/don-hang/tinh-tien/', {'customer_code':'KH00000001','cart':value})
            self.assertEqual(response.status_code, 400)
            self.assertEqual(set(response.json()), {'error'})
        preview = self.client.post('/don-hang/tinh-tien/', {'customer_code':'KH00000001','cart':'{}'})
        self.assertEqual(preview.json()['total'], '0')
        self.assertEqual(preview.json()['items'], [])
        self.assertEqual(self.client.post('/don-hang/tinh-tien/', {'cart':'{}'}).status_code, 400)
        self.assertEqual(self.client.post('/don-hang/DH99999/tinh-tien/', {'cart':'{}'}).status_code, 404)
        for path in ['/don-hang/khach-hang/?q=Nguy', f'/don-hang/{order.pk}/', '/khach-hang/']:
            response = self.client.get(path)
            self.assertNotContains(response, Customer.objects.get(pk='KH00000001').phone)
            self.assertNotContains(response, 'cost_price_at_sale')
        for target in ['orders.selectors.customers','orders.views.quote']:
            with patch(target, side_effect=DatabaseError):
                response = self.client.get('/don-hang/khach-hang/') if target.endswith('customers') else self.client.post('/don-hang/tinh-tien/', {})
            self.assertEqual(response.status_code, 503)
            self.assertEqual(set(response.json()), {'error'})
        protected = Client(enforce_csrf_checks=True);protected.force_login(self.owner)
        for url, method in [('/san-pham/cap-ma/','post'),('/don-hang/tinh-tien/','post'),
                            (f'/don-hang/{order.pk}/tinh-tien/','post'),('/nhap/orders/','post'),('/nhap/orders/','delete')]:
            with self.subTest(csrf=url, method=method):
                self.assertEqual(getattr(protected, method)(url).status_code, 403)

    def test_stored_markup_escaped_and_sessions_invalid_after_soft_delete(self):
        malicious = '<img src=x onerror=alert(10)>'
        Product.objects.filter(pk='MUC02').update(name=malicious)
        self.client.force_login(self.sales)
        response = self.client.get('/san-pham/MUC02/')
        self.assertNotContains(response, malicious)
        self.assertContains(response, '&lt;img')
        self.sales.is_active = False
        self.sales.save(update_fields=['is_active'])
        self.assertEqual(self.client.get('/don-hang/').status_code, 302)

    def test_order_detail_and_product_picker_queries_do_not_grow_with_line_count(self):
        order = self.order()
        with self.assertNumQueries(2):
            row = order_data(order.pk)
        self.assertEqual(len(row['items']), 1)
        services.update_order(actor=self.sales, code=order.pk, cart={'MUC02':'2','CA001':'1'}, version=0)
        with self.assertNumQueries(2):
            row = order_data(order.pk)
        self.assertEqual(len(row['items']), 2)
        self.assertTrue(all('cost_price_at_sale' not in item for item in row['items']))
        with self.assertNumQueries(1):
            rows = products()
        self.assertGreater(len(rows), 2)
        with self.assertNumQueries(1):
            self.report()
