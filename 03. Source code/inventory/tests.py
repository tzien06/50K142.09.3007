from decimal import Decimal
from io import StringIO
from unittest.mock import patch
from django.core.management import call_command
from django.db import DatabaseError
from django.test import TestCase
from accounts.models import User
from catalog.models import Product
from core.models import AuditLog, Draft
from .models import Stock, StockHistory
from . import services


class InventoryTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', stdout=StringIO())

    def login(self, role='KHO'):
        user = User.objects.get(role_id=role)
        self.client.force_login(user)
        return user

    def test_role_matrix_all_routes_and_post(self):
        for role in ['CH', 'BH', 'KHO']:
            self.login(role)
            for path, allowed in [('/ton-kho/xem/', ['CH', 'BH']), ('/ton-kho/', ['CH', 'KHO']), ('/ton-kho/tra-cuu/', ['CH', 'KHO']), ('/ton-kho/cap-nhat/', ['CH', 'KHO']), ('/ton-kho/cap-nhat/MUC02/', ['CH', 'KHO'])]:
                self.assertEqual(self.client.get(path).status_code, 200 if role in allowed else 403, (role, path))
            if role == 'BH':
                self.assertEqual(self.client.post('/ton-kho/cap-nhat/MUC02/', {'quantity': '10'}).status_code, 403)

    def test_stock_search_empty_invalid_all_unicode(self):
        self.login('BH')
        self.assertContains(self.client.get('/ton-kho/xem/'), 'Nhập tên sản phẩm hoặc nhấn Xem tất cả')
        self.assertContains(self.client.get('/ton-kho/xem/?search=1'), 'Vui lòng nhập từ khóa hoặc nhấn Xem tất cả')
        self.assertContains(self.client.get('/ton-kho/xem/', {'q': '@#$'}), 'Từ khóa không hợp lệ')
        response = self.client.get('/ton-kho/xem/', {'q': 'MỰC KHÔ'})
        self.assertEqual(len(response.context['rows']), 6)
        self.assertEqual(len(self.client.get('/ton-kho/xem/', {'q': 'Mực khô 11–15 con'}).context['rows']), 1)
        self.assertEqual(len(self.client.get('/ton-kho/xem/?all=1&q=@#$').context['rows']), 10)
        self.assertContains(self.client.get('/ton-kho/xem/?q=xyz'), 'Không tìm thấy sản phẩm phù hợp!')

    def test_lookup_status_boundaries_and_initial_selection(self):
        self.login()
        stock = Stock.objects.get(product_id='MUC02')
        stock.quantity = stock.minimum
        stock.save()
        response = self.client.get('/ton-kho/tra-cuu/', {'status': 'Sắp hết'})
        self.assertIn('MUC02', [r['product_id'] for r in response.context['rows']])
        self.assertNotIn('MUC04', [r['product_id'] for r in response.context['rows']])
        response = self.client.get('/ton-kho/tra-cuu/?product=MUC02')
        self.assertEqual(len(response.context['rows']), 1)
        self.assertContains(response, 'Định mức tối thiểu:')
        self.assertContains(self.client.get('/ton-kho/tra-cuu/?search=1'), 'Vui lòng nhập từ khóa hoặc chọn trạng thái tồn')
        self.assertContains(self.client.get('/ton-kho/tra-cuu/?status=hacked'), 'Từ khóa không hợp lệ')

    def test_overview_counts_real_data(self):
        self.login()
        response = self.client.get('/ton-kho/')
        self.assertEqual((response.context['total'], response.context['empty'], response.context['low']), (10, 1, 3))
        self.assertEqual(response.context['rows'][0]['product_id'], 'MUC04')

    def test_read_only_and_prices_never_projected(self):
        self.login()
        Product.objects.filter(pk='MUC02').update(cost_price=987654321)
        before = list(Stock.objects.values())
        for path in ['/ton-kho/', '/ton-kho/tra-cuu/?q=Mực', '/ton-kho/cap-nhat/', '/ton-kho/cap-nhat/MUC02/']:
            response = self.client.get(path)
            self.assertNotContains(response, '987654321')
            self.assertNotContains(response, 'giá nhập')
            for row in response.context.get('rows', []):
                self.assertNotIn('cost_price', row)
        self.assertEqual(before, list(Stock.objects.values()))
        self.assertFalse(StockHistory.objects.exists())
        self.login('BH')
        response = self.client.get('/ton-kho/xem/?all=1')
        self.assertNotContains(response, '987654321')
        self.assertTrue(all('cost_price' not in row for row in response.context['rows']))

    def test_receipt_decimal_rounding_and_zero_boundary(self):
        actor = self.login()
        stock = Stock.objects.get(product_id='MUC02')
        services.receive(code=stock.code, quantity=Decimal('0.03'), note='', actor=actor, expected='32')
        stock.refresh_from_db()
        self.assertEqual(stock.minimum, Decimal('0.01'))
        self.assertEqual(stock.quantity, Decimal('32.03'))
        stock.quantity = Decimal('0')
        stock.minimum = Decimal('0')
        self.assertEqual(stock.status, 'Hết hàng')
        stock.quantity = Decimal('0.01')
        self.assertEqual(stock.status, 'Còn đủ')

    def test_invalid_quantity_no_writes(self):
        self.login()
        for quantity in ['', '0', '-5', 'abc', 'NaN', 'Infinity', '0.001', '10000000']:
            response = self.client.post('/ton-kho/cap-nhat/MUC02/', {'quantity': quantity})
            self.assertContains(response, 'Số lượng không hợp lệ')
            self.assertNotIn('confirm', response.context)
        self.assertFalse(StockHistory.objects.exists())

    def confirm(self, quantity='10', note='Nhập thêm'):
        data = {'quantity': quantity, 'note': note}
        response = self.client.post('/ton-kho/cap-nhat/MUC02/', data)
        self.assertTrue(response.context['confirm'])
        return dict(data, confirm='1', token=response.context['token'])

    def test_confirm_receive_history_audit_minimum_and_replay(self):
        user = self.login()
        Draft.objects.create(user=user, form_key='inventory-update-MUC02', payload={'quantity': '10'})
        data = self.confirm()
        self.assertFalse(StockHistory.objects.exists())
        response = self.client.post('/ton-kho/cap-nhat/MUC02/', data, follow=True)
        self.assertContains(response, 'Cập nhật tồn kho thành công!')
        stock = Stock.objects.get(product_id='MUC02')
        self.assertEqual((stock.quantity, stock.minimum, stock.last_received), (42, 2, 10))
        history = StockHistory.objects.get()
        self.assertEqual((history.before, history.after, history.actor, history.kind), (32, 42, user, 'Nhập'))
        self.assertEqual(AuditLog.objects.get(action='inventory_update').details['after'], '42.00')
        self.assertFalse(Draft.objects.filter(user=user, form_key='inventory-update-MUC02').exists())
        self.assertContains(self.client.post('/ton-kho/cap-nhat/MUC02/', data), 'Tồn kho đã thay đổi')
        self.assertEqual(StockHistory.objects.count(), 1)

    def test_tampered_confirmation_and_stale_stock(self):
        self.login()
        data = self.confirm()
        self.assertContains(self.client.post('/ton-kho/cap-nhat/MUC02/', dict(data, quantity='20')), 'Tồn kho đã thay đổi')
        Stock.objects.filter(product_id='MUC02').update(quantity=40)
        self.assertContains(self.client.post('/ton-kho/cap-nhat/MUC02/', data), 'Tồn kho đã thay đổi')
        self.assertFalse(StockHistory.objects.exists())

    def test_atomic_rollback_when_audit_fails(self):
        actor = self.login()
        stock = Stock.objects.get(product_id='MUC02')
        with patch('inventory.services.AuditLog.objects.create', side_effect=DatabaseError):
            with self.assertRaises(DatabaseError):
                services.receive(code=stock.code, quantity=Decimal('10'), note='', actor=actor, expected='32')
        stock.refresh_from_db()
        self.assertEqual(stock.quantity, 32)
        self.assertFalse(StockHistory.objects.exists())

    def test_database_failures_and_preserve_input(self):
        self.login()
        for path in ['/ton-kho/', '/ton-kho/tra-cuu/', '/ton-kho/cap-nhat/', '/ton-kho/xem/?all=1', '/ton-kho/cap-nhat/MUC02/']:
            with patch('inventory.views.stock_rows', side_effect=DatabaseError):
                if 'xem' in path:
                    self.login('CH')
                self.assertContains(self.client.get(path), 'Có lỗi xảy ra!', status_code=503)
        data = self.confirm()
        with patch('inventory.services.receive', side_effect=DatabaseError):
            response = self.client.post('/ton-kho/cap-nhat/MUC02/', data)
        self.assertContains(response, 'Có lỗi xảy ra!', status_code=503)
        self.assertEqual(response.context['form']['quantity'].value(), '10')

    def test_soft_deleted_product_and_overflow(self):
        self.login()
        Stock.objects.filter(product_id='MUC02').update(quantity=Decimal('9999999.99'))
        self.assertContains(self.client.post('/ton-kho/cap-nhat/MUC02/', {'quantity': '0.01'}), 'Số lượng không hợp lệ')
        Product.objects.get(pk='MUC02').delete()
        self.assertEqual(self.client.get('/ton-kho/cap-nhat/MUC02/').status_code, 404)
        self.assertEqual(self.client.post('/ton-kho/cap-nhat/MUC02/', {'quantity': '1'}).status_code, 404)

    def test_draft_role_and_product_isolation(self):
        self.login()
        response = self.client.post('/nhap/inventory-update-MUC02/', {'quantity': '10', 'note': 'lô mới'}, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.get('/nhap/inventory-update-MUC01/').json()['payload'], {})
        self.login('BH')
        self.assertEqual(self.client.get('/nhap/inventory-update-MUC02/').status_code, 403)
