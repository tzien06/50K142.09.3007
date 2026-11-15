import hashlib
import json
from io import StringIO
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from unittest.mock import patch
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, SimpleTestCase
from accounts.models import User
from core.models import AuditLog, Draft
from core.management.commands.backup_db import Command


class DraftReliabilityTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_demo', stdout=StringIO())

    def test_round_trip_after_logout_for_each_editable_form(self):
        samples = [
            ('CH','products',{'name':'Cá nháp','unit':'Kg','cost_price':'180000'}),
            ('CH','product-edit-CA001',{'name':'Cá đổi nháp','retail_price':'220000'}),
            ('CH','accounts',{'phone':'0912345678','full_name':'Tên nháp','role':'KHO'}),
            ('BH','customer-add',{'name':'Khách nháp','address':'Địa chỉ','note':'Nhớ giao hàng'}),
            ('BH','customer-edit-KH00000001',{'name':'Sửa nháp','note':'Ghi chú'}),
            ('BH','orders',{'customer_code':'KH00000001','cart':'{"MUC02":"2"}','submission_key':'9f887b18-3e55-40e0-a532-dcdd1ac9af69'}),
            ('KHO','inventory-update-MUC02',{'quantity':'10','note':'Lô hàng nhập dở'}),
        ]
        for role,key,payload in samples:
            with self.subTest(key=key):
                user = User.objects.get(role_id=role)
                self.client.force_login(user)
                self.assertEqual(self.client.post(f'/nhap/{key}/',payload,content_type='application/json').status_code,200)
                self.assertContains(self.client.get('/dang-xuat/'),'Dữ liệu đang nhập đã được lưu nháp')
                self.client.post('/dang-xuat/',{'action':'confirm'})
                self.assertNotIn('_auth_user_id',self.client.session)
                self.assertEqual(self.client.post('/dang-nhap/',{'phone':user.pk,'password':'Demo@12345'}).status_code,302)
                self.assertEqual(self.client.get(f'/nhap/{key}/').json()['payload'],payload)
                self.client.force_login(User.objects.get(role_id='CH' if role!='CH' else 'BH'))
                response=self.client.get(f'/nhap/{key}/')
                if response.status_code==200:
                    self.assertEqual(response.json()['payload'],{})

    def test_empty_drafts_do_not_claim_data_saved(self):
        self.client.force_login(User.objects.get(role_id='CH'))
        for key,payload in [('orders',{'cart':'{}','customer_code':'','submission_key':'technical-key'}),('products',{'name':'','unit':'Kg'}),('accounts',{'phone':'','full_name':''})]:
            self.assertEqual(self.client.post(f'/nhap/{key}/',payload,content_type='application/json').status_code,200)
        self.assertFalse(Draft.objects.exists())
        Draft.objects.create(user_id='0900000001',form_key='orders',payload={'cart':'{}'})
        self.assertNotContains(self.client.get('/dang-xuat/'),'Dữ liệu đang nhập đã được lưu nháp')

    def test_password_and_private_prices_never_saved_as_order_draft(self):
        self.client.force_login(User.objects.get(role_id='BH'))
        for payload in [{'password':'plaintext'},{'cost_price':'123'},{'phone':'0912345678'}]:
            self.assertEqual(self.client.post('/nhap/orders/',payload,content_type='application/json').status_code,400)
        self.assertFalse(Draft.objects.exists())

    def test_legacy_draft_reads_strip_passwords_and_private_fields(self):
        user = User.objects.get(role_id='BH')
        self.client.force_login(user)
        for key in ['customer-add', 'customer-edit-KH00000001', 'orders']:
            Draft.objects.create(user=user, form_key=key, payload={'password':'secret', 'phone':'0988888888', 'cost_price':'1234567'})
            response = self.client.get(f'/nhap/{key}/')
            self.assertEqual(response.json()['payload'], {})
            self.assertNotContains(response, 'secret')

    def test_staff_cancel_returns_compact_customer_card_without_private_data(self):
        self.client.force_login(User.objects.get(role_id='BH'))
        response = self.client.post('/khach-hang/huy/', {'code':'KH00000001'}, follow=True)
        self.assertContains(response, 'customer-information-compact')
        self.assertNotContains(response, 'Tổng doanh thu')
        self.assertNotContains(self.client.get('/khach-hang/KH00000001/'), 'customer-information-compact')

    def test_required_audit_actions_have_actor_time_target(self):
        from catalog.services import update_product
        from catalog.forms import EDIT_FIELDS
        from catalog.models import Product
        from inventory.services import receive
        from orders.services import create_order,update_order,delete_order,pay_order
        from uuid import uuid4
        from decimal import Decimal
        owner=User.objects.get(role_id='CH')
        product=Product.objects.get(pk='MUC02')
        data={key:getattr(product,key) for key in EDIT_FIELDS}
        data['retail_price']+=1000
        update_product(product.pk,data,owner)
        receive(code=product.pk,quantity=Decimal(10),note='Audit',actor=owner,expected='32')
        order=create_order(actor=owner,customer_code='KH00000001',cart={'MUC02':'2'},submission_key=uuid4())
        update_order(actor=owner,code=order.pk,cart={'MUC02':'3'},version=0)
        delete_order(actor=owner,code=order.pk)
        paid=create_order(actor=owner,customer_code='KH00000001',cart={'MUC02':'1'},submission_key=uuid4())
        pay_order(actor=owner,code=paid.pk)
        self.client.force_login(owner)
        self.client.post('/dang-xuat/',{'action':'confirm'})
        for action in ['product_update','inventory_update','order_update','order_delete','payment_confirm','logout']:
            row=AuditLog.objects.get(action=action)
            self.assertEqual(row.actor,owner)
            self.assertIsNotNone(row.created_at)
            if action!='logout':
                self.assertTrue(row.target)


class BackupTests(SimpleTestCase):
    def test_online_backup_wal_manifest_restore_and_retention(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            source=root/'source.sqlite3'
            original=sqlite3.connect(source)
            try:
                original.execute('PRAGMA journal_mode=WAL')
                original.execute('CREATE TABLE draft (user TEXT, payload TEXT)')
                original.execute('INSERT INTO draft VALUES (?, ?)',('0900000001','{"quantity":"10"}'))
                original.commit()
                config={'ENGINE':'django.db.backends.sqlite3','NAME':str(source)}
                connection=type('BackupConnection',(),{'settings_dict':config})()
                with patch('core.management.commands.backup_db.connections',{'default':connection}):
                    for _ in range(3):
                        Command(stdout=StringIO()).handle(database='default',output_dir=str(root/'copies'),keep=2)
                copies=list((root/'copies').glob('*.sqlite3'))
                self.assertEqual(len(copies),2)
                for backup in copies:
                    record=json.loads(backup.with_suffix('.json').read_text(encoding='utf-8'))
                    self.assertEqual(record['sha256'],hashlib.sha256(backup.read_bytes()).hexdigest())
                    restored=sqlite3.connect(backup)
                    try:
                        self.assertEqual(restored.execute('SELECT user,payload FROM draft').fetchone(),('0900000001','{"quantity":"10"}'))
                        self.assertEqual(restored.execute('PRAGMA quick_check').fetchone(),('ok',))
                    finally:
                        restored.close()
                self.assertFalse(list((root/'copies').glob('*.part')))
                self.assertEqual(original.execute('SELECT COUNT(*) FROM draft').fetchone()[0],1)
            finally:
                original.close()

    def test_invalid_source_and_unsupported_backend(self):
        for engine,name in [('django.db.backends.sqlite3',':memory:'),('django.db.backends.postgresql','sample')]:
            connection=type('BackupConnection',(),{'settings_dict':{'ENGINE':engine,'NAME':name}})()
            with patch('core.management.commands.backup_db.connections',{'default':connection}):
                with self.assertRaises(CommandError):
                    Command(stdout=StringIO()).handle(database='default',output_dir='unused',keep=0)
