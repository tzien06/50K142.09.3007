import json
import uuid
from decimal import Decimal
from io import StringIO
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import DatabaseError, close_old_connections
from django.test import TestCase, TransactionTestCase, Client
from django.utils import timezone
from accounts.models import User
from catalog.models import Product
from customers.models import Customer
from core.models import AuditLog, Draft
from inventory.models import Stock, StockHistory
from .models import Order
from . import services


class OrderTests(TestCase):
    def test_edit_line_unit_persists_without_changing_price_stock_or_product(self):
        order = self.create({'MUC02': '1'})
        before_stock = Stock.objects.get(product_id='MUC02').quantity
        before_total = order.total
        product_unit = Product.objects.get(pk='MUC02').unit
        for value in ['{"MUC02":""}', '{"MUC02":"12345678901"}', '[]']:
            with self.assertRaises(ValidationError):
                services.update_order(actor=self.actor, code=order.pk, cart={'MUC02':'1'}, version=order.version, units=value)
        response = self.client.post(f'/don-hang/{order.pk}/sua/', {
            'cart': '{"MUC02":"1"}', 'version': str(order.version), 'units': '{"MUC02":"gói"}',
        })
        self.assertEqual(response.status_code, 302)
        order.refresh_from_db()
        self.assertEqual(order.items.get().unit, 'gói')
        self.assertEqual(order.total, before_total)
        self.assertEqual(Stock.objects.get(product_id='MUC02').quantity, before_stock)
        self.assertEqual(Product.objects.get(pk='MUC02').unit, product_unit)
        preview = self.client.post(f'/don-hang/{order.pk}/tinh-tien/', {'cart':'{"MUC02":"1"}'})
        self.assertEqual(preview.json()['items'][0]['unit'], 'gói')
        services.update_order(actor=self.actor, code=order.pk, cart={'MUC02':'1'}, version=order.version)
        self.assertEqual(order.items.get().unit, 'gói')

    def test_create_ui_validation_and_date_contracts(self):
        response = self.client.get('/don-hang/tao/')
        self.assertContains(response, 'data-order-submit-hit')
        self.assertContains(response, 'data-order-customer-error')
        self.assertContains(response, 'data-order-cart-error')
        response = self.client.get('/don-hang/tra-cuu/')
        self.assertContains(response, 'data-date', count=2)
        response = self.client.post('/don-hang/tao/', {
            'customer_code': self.customer.pk, 'cart': '{"MUC02":"1"}',
            'submission_key': str(uuid.uuid4()), 'unit': 'Thùng',
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.get().items.get().unit, 'kg')

    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', stdout=StringIO())

    def setUp(self):
        self.actor = User.objects.get(role_id='BH')
        self.client.force_login(self.actor)
        self.customer = Customer.objects.get(pk='KH00000001')

    def create(self, cart=None, key=None):
        return services.create_order(actor=self.actor, customer_code=self.customer.pk, cart=cart or {'MUC02': '2', 'MUC03': '1'}, submission_key=key or uuid.uuid4())

    def test_quote_empty_cart_and_validation_contract(self):
        for cart in ['{}', '{ }', '\n{\n}\n']:
            response = self.client.post('/don-hang/tinh-tien/', {'customer_code': self.customer.pk, 'cart': cart})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()['items'], [])
            self.assertEqual(response.json()['total'], '0')
        for data in [
            {'cart': '{}'},
            {'customer_code': self.customer.pk, 'cart': '{"MUC02":"0"}'},
            {'customer_code': self.customer.pk, 'cart': '[]'},
            {'customer_code': self.customer.pk, 'cart': 'invalid'},
        ]:
            response = self.client.post('/don-hang/tinh-tien/', data)
            self.assertEqual(response.status_code, 400)
            self.assertIn('error', response.json())
        self.assertFalse(Order.objects.exists())

    def test_selected_customer_survives_invalid_draft_cart(self):
        Draft.objects.create(user=self.actor, form_key='orders', payload={
            'customer_code': self.customer.pk, 'cart': '{"MUC02":"0"}',
        })
        response = self.client.get('/don-hang/tao/')
        self.assertEqual(response.context['customer']['code'], self.customer.pk)
        self.assertNotContains(response, self.customer.phone)


    def test_price_matrix_threshold_and_rounding(self):
        product = Product.objects.get(pk='MUC02')
        for group, low, high in [('LE', 'retail_price', 'retail_price'), ('LETT', 'loyal_retail_price', 'loyal_retail_price'), ('SI', 'retail_price', 'wholesale_price'), ('SITT', 'loyal_retail_price', 'loyal_wholesale_price')]:
            self.assertEqual(services.sale_price(product, group, Decimal(product.wholesale_threshold)-1), getattr(product, low))
            self.assertEqual(services.sale_price(product, group, Decimal(product.wholesale_threshold)), getattr(product, high))
        Product.objects.filter(pk=product.pk).update(retail_price=101)
        order = self.create({'MUC02': '0.5'})
        self.assertEqual(order.total, 51)

    def test_create_snapshot_and_idempotency(self):
        key = uuid.uuid4()
        before = Stock.objects.get(product_id='MUC02')
        cost = Product.objects.get(pk='MUC02').cost_price
        order = self.create(key=key)
        self.assertEqual(order.status, 'Đang xử lý')
        self.assertEqual(order.customer_group_id, 'LE')
        self.assertEqual(order.items.get(product_id='MUC02').cost_price_at_sale, cost)
        self.assertEqual(Stock.objects.get(pk=before.pk).quantity, before.quantity-2)
        self.assertEqual(StockHistory.objects.count(), 2)
        self.assertEqual(self.create(key=key).pk, order.pk)
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(StockHistory.objects.count(), 2)
        self.customer.group_id = 'SITT'
        self.customer.save()
        Product.objects.filter(pk='MUC02').update(cost_price=987654321)
        order.refresh_from_db()
        self.assertEqual(order.customer_group_id, 'LE')
        self.assertEqual(order.items.get(product_id='MUC02').cost_price_at_sale, cost)

    def test_missing_invalid_overstock_and_forged_price(self):
        for cart in [{}, {'MUC02': '0'}, {'MUC02': '-1'}, {'MUC02': 'NaN'}, {'MUC02': 'Infinity'}, {'MUC02': '1.001'}, {'MUC02': True}, {'MUC02': '10000000'}, {'XXXXX': '1'}, {'MUC04': '1'}]:
            with self.assertRaises(ValidationError):
                services.create_order(actor=self.actor, customer_code=self.customer.pk, cart=cart, submission_key=uuid.uuid4())
        self.assertFalse(Order.objects.exists())
        response = self.client.post('/don-hang/tao/', {})
        self.assertContains(response, 'Không được để trống!')
        response = self.client.post('/don-hang/tao/', {'customer_code': self.customer.pk, 'cart': '{"MUC02":"1"}', 'submission_key': str(uuid.uuid4()), 'total': '1', 'sale_price': '1', 'customer_group_id': 'SITT'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Order.objects.get().total, Product.objects.get(pk='MUC02').retail_price)
        self.assertEqual(Order.objects.get().customer_group_id, 'LE')

    def test_creation_rollback_midway(self):
        before = list(Stock.objects.order_by('pk').values('pk', 'quantity'))
        original = StockHistory.objects.create
        count = 0
        def failing(**kwargs):
            nonlocal count
            count += 1
            if count == 2:
                raise DatabaseError('failure')
            return original(**kwargs)
        with patch('orders.services.StockHistory.objects.create', side_effect=failing):
            with self.assertRaises(DatabaseError):
                self.create()
        self.assertEqual(before, list(Stock.objects.order_by('pk').values('pk', 'quantity')))
        self.assertFalse(Order.objects.exists())
        self.assertFalse(StockHistory.objects.exists())

    def test_edit_deltas_snapshot_and_stale_version(self):
        order = self.create()
        original_cost = order.items.get(product_id='MUC02').cost_price_at_sale
        Customer.objects.filter(pk=self.customer.pk).update(group_id='SITT')
        Product.objects.filter(pk='MUC02').update(cost_price=987654321)
        services.update_order(actor=self.actor, code=order.pk, cart={'MUC02': '10', 'CA001': '3'}, version=0)
        self.assertEqual(Stock.objects.get(product_id='MUC02').quantity, 22)
        self.assertEqual(Stock.objects.get(product_id='MUC03').quantity, 18)
        self.assertEqual(Stock.objects.get(product_id='CA001').quantity, 47)
        order.refresh_from_db()
        self.assertEqual(order.customer_group_id, 'LE')
        self.assertEqual(order.updated_by, self.actor)
        self.assertIsNotNone(order.updated_at)
        self.assertEqual(order.items.get(product_id='MUC02').cost_price_at_sale, original_cost)
        self.assertTrue(AuditLog.objects.filter(action='order_update', actor=self.actor).exists())
        with self.assertRaises(ValidationError):
            services.update_order(actor=self.actor, code=order.pk, cart={'MUC02': '1'}, version=0)

    def test_edit_failure_rollback_and_insufficient_delta(self):
        order = self.create()
        with self.assertRaises(ValidationError):
            services.update_order(actor=self.actor, code=order.pk, cart={'MUC02': '33'}, version=0)
        with patch('orders.services.AuditLog.objects.create', side_effect=DatabaseError):
            with self.assertRaises(DatabaseError):
                services.update_order(actor=self.actor, code=order.pk, cart={'MUC02': '10'}, version=0)
        self.assertEqual(Stock.objects.get(product_id='MUC02').quantity, 30)
        self.assertEqual(order.items.get(product_id='MUC02').quantity, 2)

    def test_delete_soft_return_once_and_audit(self):
        order = self.create()
        services.delete_order(actor=self.actor, code=order.pk)
        order.refresh_from_db()
        self.assertEqual(order.status, 'Đã xóa')
        self.assertEqual(order.deleted_by, self.actor)
        self.assertIsNotNone(order.deleted_at)
        self.assertEqual(order.items.count(), 2)
        self.assertEqual(Stock.objects.get(product_id='MUC02').quantity, 32)
        self.assertTrue(AuditLog.objects.filter(action='order_delete').exists())
        with self.assertRaises(ValidationError):
            services.delete_order(actor=self.actor, code=order.pk)
        self.assertEqual(Stock.objects.get(product_id='MUC02').quantity, 32)

    def test_pay_no_double_stock_and_finalized_block(self):
        order = self.create()
        before = list(Stock.objects.order_by('pk').values('pk', 'quantity'))
        history_count = StockHistory.objects.count()
        services.pay_order(actor=self.actor, code=order.pk)
        order.refresh_from_db()
        self.assertEqual(order.status, 'Đã hoàn tất')
        self.assertEqual(order.paid_by, self.actor)
        self.assertIsNotNone(order.paid_at)
        for action in [services.delete_order, services.pay_order]:
            with self.assertRaises(ValidationError):
                action(actor=self.actor, code=order.pk)
        with self.assertRaises(ValidationError):
            services.update_order(actor=self.actor, code=order.pk, cart={'MUC02': '10'}, version=order.version)
        self.assertEqual(before, list(Stock.objects.order_by('pk').values('pk', 'quantity')))
        self.assertEqual(history_count, StockHistory.objects.count())
        self.assertEqual(self.client.post(f'/don-hang/{order.pk}/delete/', {'confirm': '1'}).status_code, 409)

    def test_delete_and_payment_rollback_audit_failure(self):
        order = self.create()
        for action in [services.delete_order, services.pay_order]:
            with patch('orders.services.AuditLog.objects.create', side_effect=DatabaseError):
                with self.assertRaises(DatabaseError):
                    action(actor=self.actor, code=order.pk)
            order.refresh_from_db()
            self.assertEqual(order.status, 'Đang xử lý')
            self.assertEqual(Stock.objects.get(product_id='MUC02').quantity, 30)

    def test_role_matrix_and_csrf(self):
        order = self.create()
        paths = ['/don-hang/', '/don-hang/tao/', '/don-hang/tra-cuu/', '/don-hang/chon-san-pham/', '/don-hang/khach-hang/?q=Lan', f'/don-hang/{order.pk}/', f'/don-hang/{order.pk}/sua/', f'/don-hang/{order.pk}/chon-san-pham/', f'/don-hang/{order.pk}/delete/', f'/don-hang/{order.pk}/pay/']
        for role in ['CH', 'BH', 'KHO']:
            self.client.force_login(User.objects.get(role_id=role))
            for path in paths:
                self.assertEqual(self.client.get(path).status_code, 403 if role == 'KHO' else 200, (role, path))
            if role == 'KHO':
                for path in ['/don-hang/tao/', '/don-hang/tinh-tien/', f'/don-hang/{order.pk}/sua/', f'/don-hang/{order.pk}/delete/', f'/don-hang/{order.pk}/pay/']:
                    self.assertEqual(self.client.post(path).status_code, 403)
        secured = Client(enforce_csrf_checks=True)
        secured.force_login(self.actor)
        self.assertEqual(secured.post('/don-hang/tao/', {}).status_code, 403)

    def test_staff_privacy_in_all_responses(self):
        Product.objects.filter(pk='MUC02').update(cost_price=987654321)
        order = self.create()
        for path, method, data in [('/don-hang/', 'get', {}), ('/don-hang/tra-cuu/', 'get', {}), (f'/don-hang/{order.pk}/', 'get', {}), (f'/don-hang/{order.pk}/sua/', 'get', {}), ('/don-hang/chon-san-pham/', 'get', {}), ('/don-hang/khach-hang/', 'get', {'q': self.customer.name}), ('/don-hang/tinh-tien/', 'post', {'customer_code': self.customer.pk, 'cart': '{"MUC02":"1"}'})]:
            response = getattr(self.client, method)(path, data)
            for hidden in ['987654321', '987.654.321', self.customer.phone, 'cost_price', 'Tổng doanh thu', 'Tổng số đơn']:
                self.assertNotContains(response, hidden)

    def test_list_filters_and_read_only(self):
        order = self.create()
        before = list(Stock.objects.values())
        today = timezone.localdate().strftime('%d/%m/%Y')
        response = self.client.get('/don-hang/tra-cuu/', {'start': today, 'end': today, 'status': 'Đang xử lý'})
        self.assertEqual(len(response.context['rows']), 1)
        self.assertEqual(len(self.client.get('/don-hang/tra-cuu/', {'status': 'Đã hoàn tất'}).context['rows']), 0)
        self.assertEqual(len(self.client.get('/don-hang/tra-cuu/', {'q': order.pk}).context['rows']), 1)
        self.assertEqual(len(self.client.get('/don-hang/tra-cuu/', {'q': self.customer.name.upper()}).context['rows']), 1)
        self.assertContains(self.client.get('/don-hang/tra-cuu/?start=05/11/2026&end=01/11/2026'), 'Điều kiện tìm kiếm không hợp lệ!')
        self.assertContains(self.client.get('/don-hang/tra-cuu/?q=DH99999'), 'Không tìm thấy đơn hàng phù hợp!')
        self.client.get(f'/don-hang/{order.pk}/pay/')
        self.client.get(f'/don-hang/{order.pk}/delete/')
        order.refresh_from_db()
        self.assertEqual(order.status, 'Đang xử lý')
        self.assertEqual(before, list(Stock.objects.values()))

    def test_save_error_and_load_error(self):
        with patch('orders.services.create_order', side_effect=DatabaseError):
            response = self.client.post('/don-hang/tao/', {'customer_code': self.customer.pk, 'cart': '{"MUC02":"1"}', 'submission_key': str(uuid.uuid4())})
        self.assertContains(response, 'Có lỗi xảy ra!', status_code=503)
        with patch('orders.views.order_list_context', side_effect=DatabaseError):
            self.assertContains(self.client.get('/don-hang/tra-cuu/'), 'Có lỗi xảy ra!', status_code=503)

    def test_picker_keeps_stock_and_validates(self):
        response = self.client.get('/don-hang/chon-san-pham/')
        self.assertContains(response, 'Tồn kho:')
        for cart in ['{"MUC02":"0"}', '{"MUC02":"33"}']:
            self.assertEqual(self.client.post('/don-hang/chon-san-pham/', {'cart': cart}).status_code, 200)
        response = self.client.post('/don-hang/chon-san-pham/', {'cart': '{"MUC02":"2"}'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(Draft.objects.get(user=self.actor, form_key='orders').payload['cart'], '{"MUC02":"2"}')
        self.assertFalse(Order.objects.exists())

    def test_seed_optional_orders_is_idempotent(self):
        call_command('seed_demo', with_orders=True, stdout=StringIO())
        self.assertEqual(Order.objects.count(), 4)
        self.assertEqual(Order.objects.filter(status='Đã hoàn tất').count(), 2)
        quantities = list(Stock.objects.order_by('pk').values_list('quantity', flat=True))
        call_command('seed_demo', with_orders=True, stdout=StringIO())
        self.assertEqual(Order.objects.count(), 4)
        self.assertEqual(quantities, list(Stock.objects.order_by('pk').values_list('quantity', flat=True)))

    def test_picker_overstock_error_is_on_product(self):
        Stock.objects.filter(product_id='CA002').update(quantity=40)
        response = self.client.post('/don-hang/chon-san-pham/', {'cart': '{"CA002":"50"}'})
        row = next(product for product in response.context['products'] if product['code'] == 'CA002')
        self.assertEqual(row['quantity_error'], 'Số lượng vượt quá tồn kho!')
        self.assertContains(response, 'data-available="40"')
        self.assertFalse(Order.objects.exists())
        self.assertEqual(Stock.objects.get(product_id='CA002').quantity, 40)

    def test_edit_has_no_picker_and_update_success_has_no_payment_bar(self):
        order = self.create()
        response = self.client.get(f'/don-hang/{order.pk}/sua/')
        self.assertNotContains(response, 'order-open-picker')
        response = self.client.post(f'/don-hang/{order.pk}/sua/', {'cart': '{"MUC02":"3"}', 'version': '0'}, follow=True)
        self.assertContains(response, 'Cập nhật đơn hàng thành công!')
        self.assertNotContains(response, 'Xác nhận thanh toán')
        self.assertNotContains(response, 'bottom-actions')
        self.assertContains(self.client.get(f'/don-hang/{order.pk}/'), 'Xác nhận thanh toán')


    def test_completed_and_deleted_orders_offer_explanations_without_editing(self):
        completed = self.create({'MUC02':'1'})
        services.pay_order(actor=self.actor, code=completed.pk)
        deleted = self.create({'MUC02':'1'})
        services.delete_order(actor=self.actor, code=deleted.pk)
        response = self.client.get('/don-hang/tra-cuu/')
        for state in ['đã hoàn tất', 'đã xóa']:
            for action in ['sửa', 'xóa']:
                self.assertContains(response, f'Đơn hàng {state}, không thể {action}!')
        for order, state in [(completed, 'đã hoàn tất'), (deleted, 'đã xóa')]:
            self.assertContains(self.client.get(f'/don-hang/{order.pk}/delete/'), f'Đơn hàng {state}, không thể xóa!')
            result = self.client.post(f'/don-hang/{order.pk}/delete/', {'confirm':'1'})
            self.assertEqual(result.status_code, 409)
            order.refresh_from_db()
            self.assertEqual(order.status, 'Đã hoàn tất' if state == 'đã hoàn tất' else 'Đã xóa')

    def test_created_order_back_arrow_goes_to_lookup(self):
        response = self.client.post('/don-hang/tao/', {
            'customer_code':self.customer.pk, 'cart':json.dumps({'MUC02':'1'}),
            'submission_key':str(uuid.uuid4()),
        }, follow=True)
        self.assertContains(response, 'Tạo đơn hàng thành công!')
        self.assertContains(response, 'href="/don-hang/tra-cuu/" aria-label="Quay lại"')
        self.assertRegex(Order.objects.get().pk, r'^DH[0-9]{5}$')


class ConcurrentOrderTests(TransactionTestCase):
    def test_two_people_purchase_last_stock(self):
        call_command('seed_demo', stdout=StringIO())
        Stock.objects.filter(product_id='MUC02').update(quantity=1)
        barrier = Barrier(2)
        def purchase(phone):
            close_old_connections()
            actor = User.objects.get(pk=phone)
            barrier.wait(timeout=10)
            try:
                order = services.create_order(actor=actor, customer_code='KH00000001', cart={'MUC02': '1'}, submission_key=uuid.uuid4())
                return ('ok', order.pk)
            except ValidationError as error:
                return ('blocked', error.messages[0])
            finally:
                close_old_connections()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(purchase, ['0900000001', '0900000002']))
        self.assertEqual(sorted(result[0] for result in results), ['blocked', 'ok'])
        self.assertEqual(Order.objects.count(), 1)
        self.assertEqual(Stock.objects.get(product_id='MUC02').quantity, 0)
        self.assertEqual(StockHistory.objects.count(), 1)
