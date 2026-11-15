from datetime import date, datetime
from decimal import Decimal
from io import BytesIO, StringIO
from unittest.mock import patch
from django.core.management import call_command
from django.db import DatabaseError
from django.test import TestCase, Client
from django.utils import timezone
from openpyxl import load_workbook
from accounts.models import User
from catalog.models import Product
from customers.models import Customer
from orders.models import Order, OrderItem
from .forms import ReportFilterForm
from .services import build_report
from .templatetags.report_display import millions


class ReportTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', stdout=StringIO())
        cls.owner = User.objects.get(role_id='CH')
        for number, (group, product, revenue, cost) in enumerate([
            ('LE', 'CA001', 20400000, 14800000),
            ('LE', 'MUC01', 12000000, 8900000),
            ('LETT', 'CA001', 9600000, 6700000),
            ('SI', 'CA001', 28500000, 20300000),
            ('SI', 'CA002', 14000000, 10500000),
        ], 1):
            cls.make_order(number, group, product, revenue, cost)
        cls.query = {'period': 'custom', 'start': '01/10/2026', 'end': '31/10/2026'}

    @classmethod
    def make_order(cls, number, group='LE', product='CA001', revenue=1000000, cost=500000, status='Đã hoàn tất', when=None):
        from customers.forms import GROUPS
        order = Order.objects.create(code=f'DH{10000+number:05}', total=revenue, customer_id='KH00000001', customer_group_id=group, customer_group_name=dict(GROUPS)[group], created_by=cls.owner, status=status, paid_at=timezone.make_aware(datetime(2026,11,1)))
        Order.objects.filter(pk=order.pk).update(created_at=when or timezone.make_aware(datetime(2026,10,15,10)))
        OrderItem.objects.create(order=order, product_id=product, quantity=100, sale_price=Decimal(revenue)/100, cost_price_at_sale=Decimal(cost)/100, subtotal=revenue)
        return order

    def setUp(self):
        self.client.force_login(self.owner)

    def test_hand_calculated_totals_and_detail(self):
        response = self.client.get('/bao-cao/ket-qua/', self.query)
        self.assertEqual(response.status_code, 200)
        self.assertEqual((response.context['revenue'], response.context['cost'], response.context['profit']), (Decimal(84500000), Decimal(61200000), Decimal(23300000)))
        self.assertEqual(len(response.context['rows']), 5)
        self.assertEqual(response.context['rows'][0]['profit'], Decimal(5600000))
        for text in ['84.500.000', '61.200.000', '23.300.000', '20,4', '14,8', '5,6', 'Đơn vị: triệu VNĐ']:
            self.assertContains(response, text)

    def test_snapshot_prices_and_customer_group_not_current_values(self):
        Product.objects.update(cost_price=999999999)
        Customer.objects.update(group_id='SITT')
        response = self.client.get('/bao-cao/ket-qua/', {**self.query, 'group': 'SI', 'product': 'CA001'})
        self.assertEqual((response.context['revenue'], response.context['cost'], response.context['profit']), (28500000, 20300000, 8200000))
        self.assertEqual(len(response.context['rows']), 1)
        self.assertNotContains(response, '999999999')

    def test_completed_only_and_inclusive_vietnamese_dates(self):
        for number, status in [(10,'Đang xử lý'),(11,'Đã xóa')]:
            self.make_order(number, status=status)
        self.make_order(12, when=timezone.make_aware(datetime(2026,9,30,23,59)))
        self.make_order(13, when=timezone.make_aware(datetime(2026,11,1)))
        self.make_order(14, when=timezone.make_aware(datetime(2026,10,1)))
        self.make_order(15, when=timezone.make_aware(datetime(2026,10,31,23,59,59)))
        response = self.client.get('/bao-cao/ket-qua/', self.query)
        self.assertEqual(response.context['revenue'], 86500000)
        self.assertEqual(response.context['cost'], 62200000)

    def test_current_week_month_quarter_and_leap_year(self):
        with patch('reports.forms.timezone.localdate', return_value=date(2026,11,13)):
            for period, first, last in [('week',date(2026,11,9),date(2026,11,15)),('month',date(2026,11,1),date(2026,11,30)),('quarter',date(2026,10,1),date(2026,12,31))]:
                form = ReportFilterForm({'period':period})
                self.assertTrue(form.is_valid())
                self.assertEqual((form.cleaned_data['first'],form.cleaned_data['last']),(first,last))
        with patch('reports.forms.timezone.localdate', return_value=date(2024,2,10)):
            form = ReportFilterForm({'period':'month','start':'bad','end':'bad'})
            self.assertTrue(form.is_valid())
            self.assertEqual(form.cleaned_data['last'],date(2024,2,29))

    def test_invalid_filters_and_missing_dates(self):
        for query in [{'period':'custom'}, {**self.query,'start':'31/10/2026','end':'01/10/2026'}, {**self.query,'start':'31/02/2026'}, {**self.query,'product':'missing'}, {**self.query,'group':'missing'}, {'period':'bad'}]:
            self.assertEqual(self.client.get('/bao-cao/ket-qua/', query).status_code,400)
            self.assertEqual(self.client.get('/bao-cao/excel/', query).status_code,400)

    def test_empty_data_and_export_rejected(self):
        query = {**self.query,'group':'SITT'}
        response = self.client.get('/bao-cao/ket-qua/',query)
        self.assertEqual(response.context['profit'],0)
        self.assertContains(response,'Không có dữ liệu giao dịch trong khoảng thời gian này')
        self.assertNotContains(response,'data-report-export')
        self.assertEqual(self.client.get('/bao-cao/excel/',query).status_code,400)

    def test_owner_only_all_routes_no_private_data_to_staff(self):
        for role in ['CH','BH','KHO']:
            self.client.force_login(User.objects.get(role_id=role))
            for path in ['/bao-cao/','/bao-cao/ket-qua/','/bao-cao/excel/']:
                response = self.client.get(path,self.query)
                self.assertEqual(response.status_code,200 if role=='CH' else 403)
                if role != 'CH':
                    self.assertNotContains(response,'84.500.000',status_code=403)
                    self.assertNotContains(response,'61.200.000',status_code=403)
                    self.assertNotIn('rows',response.context)
            self.assertEqual(self.client.post('/bao-cao/huy/').status_code,302 if role=='CH' else 403)
        self.client.logout()
        self.assertEqual(self.client.get('/bao-cao/excel/',self.query).status_code,302)

    def test_excel_matches_exact_money_and_filters(self):
        response = self.client.get('/bao-cao/excel/',self.query)
        self.assertEqual(response.status_code,200)
        self.assertIn('attachment;',response['Content-Disposition'])
        self.assertEqual(response['Cache-Control'],'private, no-store')
        workbook = load_workbook(BytesIO(response.content),data_only=True)
        sheet = workbook.active
        self.assertEqual(tuple(cell.value for cell in sheet[10]),('Tổng cộng',None,84500000,61200000,23300000))
        self.assertEqual(sheet['C5'].value,20400000)
        self.assertEqual(sheet['C5'].number_format,'#,##0;[Red]-#,##0')
        response = self.client.get('/bao-cao/excel/',{**self.query,'product':'MUC01','group':'LE'})
        sheet = load_workbook(BytesIO(response.content),data_only=True).active
        self.assertEqual(sheet['C6'].value,12000000)

    def test_excel_product_names_are_not_formulas(self):
        Product.objects.filter(pk='CA001').update(name='=2+2')
        response = self.client.get('/bao-cao/excel/',self.query)
        sheet = load_workbook(BytesIO(response.content),data_only=False).active
        self.assertEqual(sheet['B5'].value,'=2+2')
        self.assertEqual(sheet['B5'].data_type,'s')

    def test_cancel_reset_csrf_and_read_only(self):
        secured = Client(enforce_csrf_checks=True)
        secured.force_login(self.owner)
        self.assertEqual(secured.post('/bao-cao/huy/').status_code,403)
        before = list(Order.objects.values())
        self.client.get('/bao-cao/ket-qua/',self.query)
        self.client.get('/bao-cao/excel/',self.query)
        response = self.client.post('/bao-cao/huy/',follow=True)
        self.assertContains(response,'Hủy thành công')
        self.assertEqual(response.context['selected']['period'],'month')
        self.assertEqual(response.context['selected']['product'],'')
        self.assertEqual(before,list(Order.objects.values()))

    def test_database_and_export_errors(self):
        with patch('reports.services.build_report',side_effect=DatabaseError):
            self.assertContains(self.client.get('/bao-cao/ket-qua/',self.query),'Có lỗi xảy ra!',status_code=503)
        with patch('reports.services.workbook_bytes',side_effect=OSError):
            self.assertEqual(self.client.get('/bao-cao/excel/',self.query).status_code,503)

    def test_cost_rounding_and_negative_profit(self):
        order = self.make_order(20,product='TOM01',revenue=1,cost=100)
        order.items.update(quantity=Decimal('.01'),cost_price_at_sale=150,subtotal=1)
        response = self.client.get('/bao-cao/ket-qua/',{**self.query,'product':'TOM01'})
        self.assertEqual((response.context['revenue'],response.context['cost'],response.context['profit']),(1,2,-1))
        self.assertEqual(millions(Decimal(20400000)),'20,4')
        self.assertEqual(millions(0),'0')

    def test_print_and_no_cache(self):
        response = self.client.get('/bao-cao/ket-qua/',self.query)
        self.assertContains(response,'report-print-title')
        self.assertContains(response,'<thead>')
        self.assertContains(response,'scope="col"')
        self.assertEqual(response['Cache-Control'],'private, no-store')
