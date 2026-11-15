"""Behavior and dependency contracts for the structural 10C refactor."""
from decimal import Decimal
from io import BytesIO, StringIO
from unittest.mock import patch
import ast
from pathlib import Path

from django.core.management import call_command
from django.db import connection
from django.test import SimpleTestCase, TestCase
from django.test import TransactionTestCase
from django.test.utils import CaptureQueriesContext
from openpyxl import load_workbook

from accounts.models import Role, User
from catalog.constants import ADD_FIELDS, EDIT_FIELDS, PRICE_FIELDS
from catalog.selectors import product_data, product_page
from core.draft_policy import authorize_draft
from core.draft_selectors import read_draft
from core.draft_services import save_draft
from core.text import search_key
from customers.selectors import customer_page
from orders.quoting import quote
from orders.selectors import order_page
from reports.exporters import workbook_bytes
from core.transactions import write_atomic


class PureModuleContracts(SimpleTestCase):
    def test_constants_and_legacy_imports_keep_types_order_and_identity(self):
        from catalog import forms
        from customers.constants import GROUPS
        from customers.forms import GROUPS as legacy_groups
        self.assertIs(forms.PRICE_FIELDS, PRICE_FIELDS)
        self.assertIs(forms.EDIT_FIELDS, EDIT_FIELDS)
        self.assertIs(forms.ADD_FIELDS, ADD_FIELDS)
        self.assertIs(GROUPS, legacy_groups)
        self.assertIsInstance(PRICE_FIELDS, tuple)
        self.assertEqual(EDIT_FIELDS, ('name', 'unit') + PRICE_FIELDS)
        self.assertEqual(ADD_FIELDS, EDIT_FIELDS + ('wholesale_threshold',))
        self.assertEqual([code for code, _ in GROUPS], ['LE', 'LETT', 'SI', 'SITT'])

    def test_search_normalization_preserves_accents_and_spaces(self):
        from inventory.forms import search_key as legacy_search
        self.assertIs(legacy_search, search_key)
        self.assertEqual(search_key(' Mu\u0323C — 4–10 '), ' m\u1ee5c - 4-10 ')
        self.assertNotEqual(search_key('Cá'), search_key('Ca'))

    def test_exporter_is_pure_and_keeps_workbook_semantics(self):
        report = dict(rows=[dict(group_name='=GROUP', product_name='=PRODUCT',
                                revenue=Decimal(200000), cost=Decimal(150000), profit=Decimal(50000))],
                      revenue=Decimal(200000), cost=Decimal(150000), profit=Decimal(50000))
        sheet = load_workbook(BytesIO(workbook_bytes(report, 'Summary'))).active
        self.assertEqual(sheet['B5'].value, '=PRODUCT')
        self.assertEqual(sheet['B5'].data_type, 's')
        self.assertEqual(sheet['C5'].value, 200000)
        self.assertEqual(sheet['E6'].value, 50000)
        self.assertEqual(sheet['C5'].number_format, '#,##0;[Red]-#,##0')
        self.assertEqual(sheet.freeze_panes, 'C5')
        self.assertEqual(sheet.page_setup.orientation, 'landscape')

    def test_services_do_not_depend_on_forms_or_draft_menu(self):
        root = Path(__file__).resolve().parents[1]
        for path in ['catalog/services.py', 'customers/services.py', 'reports/services.py',
                     'orders/quoting.py', 'core/draft_policy.py']:
            tree = ast.parse((root / path).read_text(encoding='utf-8'))
            modules = [node.module or '' for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
            self.assertFalse(any(module.endswith('forms') or module.endswith('navigation') for module in modules), path)


class ReadAndDraftContracts(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', stdout=StringIO())
        cls.owner = User.objects.get(pk='0900000001')
        cls.sales = User.objects.get(pk='0900000002')

    def test_selectors_and_quote_are_read_only_and_private(self):
        with CaptureQueriesContext(connection) as queries:
            product = product_data('MUC02', False)
            list(product_page('', 1).object_list)
            customers = list(customer_page('', '', False, 1).object_list)
            list(order_page('', None, None, '', 1).object_list)
            result = quote('KH00000001', '{"MUC02":"1"}')
        self.assertNotIn('cost_price', product)
        self.assertTrue(all('phone' not in row for row in customers))
        self.assertNotIn('cost_price_at_sale', result['items'][0])
        self.assertEqual(set(result['customer']), {'code', 'name', 'group__name', 'group_id'})
        self.assertIsInstance(result['total'], str)
        self.assertTrue(all(query['sql'].lstrip().upper().startswith('SELECT') for query in queries))

    def test_empty_and_edit_quotes_keep_distinct_customer_shapes(self):
        from orders.services import create_order
        from orders.selectors import order_data
        import uuid
        order = create_order(actor=self.owner, customer_code='KH00000001',
                             cart={'MUC02':'1'}, submission_key=uuid.uuid4())
        empty = quote('KH00000001', ' {} ')
        self.assertEqual((empty['items'], empty['total']), ([], '0'))
        with CaptureQueriesContext(connection) as queries:
            result = quote(None, '{"MUC02":"1"}', order_data(order.pk))
        self.assertNotIn('group_id', result['customer'])
        self.assertEqual(set(result['customer']), {'code', 'name', 'group__name'})
        self.assertTrue(all(query['sql'].lstrip().upper().startswith('SELECT') for query in queries))

    def test_draft_policy_does_not_change_when_menu_changes(self):
        from django.core.exceptions import PermissionDenied
        with patch('core.navigation.FEATURES', []):
            authorize_draft(self.owner, 'products')
            authorize_draft(self.sales, 'orders')
            with self.assertRaises(PermissionDenied):
                authorize_draft(self.sales, 'products')

    def test_draft_read_redacts_after_role_change_and_preserves_scalar_contract(self):
        from core.models import Draft
        customer = 'KH00000001'
        key = 'customer-edit-' + customer
        Draft.objects.create(user=self.sales, form_key=key,
                             payload={'name':'Draft', 'phone':'0912345678', 'password':'secret'})
        self.assertEqual(read_draft(self.sales, key), {'name':'Draft'})
        self.client.force_login(self.owner)
        response = self.client.post('/nhap/accounts/', {'phone':True, 'full_name':None}, content_type='application/json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(read_draft(self.owner, 'accounts'), {'phone':True, 'full_name':None})
        save_draft(self.owner, 'products', {'unit':'kg'})
        self.assertFalse(Draft.objects.filter(user=self.owner, form_key='products').exists())


class WriteTransactionContracts(TransactionTestCase):
    def test_two_sqlite_writers_repeatedly_sell_last_stock_once(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        from django.db import close_old_connections
        from django.core.exceptions import ValidationError
        from inventory.models import Stock, StockHistory
        from orders.models import Order
        from orders.services import create_order
        import uuid
        call_command('seed_demo', stdout=StringIO())
        for attempt in range(5):
            Stock.objects.filter(product_id='MUC02').update(quantity=1)
            count = Order.objects.count()
            history_count = StockHistory.objects.count()
            barrier = Barrier(2)
            def purchase(phone):
                close_old_connections()
                try:
                    actor = User.objects.get(pk=phone)
                    barrier.wait(timeout=10)
                    try:
                        create_order(actor=actor, customer_code='KH00000001',
                                     cart={'MUC02':'1'}, submission_key=uuid.uuid4())
                        return 'ok'
                    except ValidationError:
                        return 'blocked'
                finally:
                    close_old_connections()
            with self.subTest(attempt=attempt), ThreadPoolExecutor(max_workers=2) as pool:
                self.assertEqual(sorted(pool.map(purchase, ['0900000001', '0900000002'])), ['blocked', 'ok'])
                self.assertEqual(Order.objects.count(), count + 1)
                self.assertEqual(StockHistory.objects.count(), history_count + 1)
                self.assertEqual(Stock.objects.get(product_id='MUC02').quantity, 0)

    def test_sqlite_writer_starts_immediate_and_restores_connection_mode(self):
        if connection.vendor != 'sqlite':
            self.skipTest('SQLite transaction implementation')
        connection.ensure_connection()
        before = connection.transaction_mode
        with CaptureQueriesContext(connection) as queries:
            with write_atomic():
                self.assertTrue(connection.in_atomic_block)
                with write_atomic():
                    pass
        sql = [query['sql'].upper() for query in queries]
        self.assertIn('BEGIN IMMEDIATE', sql)
        self.assertTrue(any('SAVEPOINT' in query for query in sql))
        self.assertEqual(connection.transaction_mode, before)
        with self.assertRaisesRegex(ValueError, 'rollback'):
            with write_atomic():
                raise ValueError('rollback')
        self.assertFalse(connection.in_atomic_block)
        self.assertEqual(connection.transaction_mode, before)
