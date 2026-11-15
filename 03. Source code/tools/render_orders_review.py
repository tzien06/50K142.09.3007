"""Render all 32 F states through real views in an isolated test database."""
import os
import sys
import json
import uuid
from io import StringIO
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from django.test import Client
from django.test.utils import setup_test_environment, setup_databases, teardown_databases
from django.core.management import call_command
from django.db import DatabaseError, transaction
from django.utils import timezone
from accounts.models import User
from catalog.models import Product
from customers.models import Customer
from core.models import Draft, IdentifierSequence
from orders.models import Order
from orders import services

setup_test_environment()
database = setup_databases(verbosity=0, interactive=False)
root = Path('artifacts/orders')
root.mkdir(parents=True, exist_ok=True)
manifest = []
try:
    call_command('seed_demo', stdout=StringIO())
    actor = User.objects.get(role_id='BH')
    customer = Customer.objects.get(pk='KH00000001')
    customer.name, customer.group_id = 'Nguyễn Văn Hải', 'SITT'
    customer.save()
    Product.objects.filter(pk='MUC02').update(retail_price=1300000, wholesale_price=1300000, loyal_retail_price=1300000, loyal_wholesale_price=1300000)
    Product.objects.filter(pk='MUC03').update(retail_price=1270000, wholesale_price=1270000, loyal_retail_price=1270000, loyal_wholesale_price=1270000)
    IdentifierSequence.objects.update_or_create(namespace='order', defaults={'value': 121})
    for i in range(9):
        order = services.create_order(actor=actor, customer_code=customer.pk, cart={'MUC02': '2', 'MUC03': '1'}, submission_key=uuid.uuid4())
        Order.objects.filter(pk=order.pk).update(created_at=timezone.make_aware(datetime(2026, 11, 1, 9, 30)) - timedelta(days=8-i))
        if i in (2, 7):
            services.pay_order(actor=actor, code=order.pk)
        if i == 6:
            services.delete_order(actor=actor, code=order.pk)
    client = Client()
    client.force_login(actor)
    def capture(prefix, response, **state):
        source = next(Path('docs/screens').glob(prefix + '_*.png'))
        (root / (source.stem + '.html')).write_bytes(response.content)
        manifest.append({'name': source.stem, **state})
    def draft(cart='{}', selected=False, key='orders'):
        Draft.objects.update_or_create(user=actor, form_key=key, defaults={'payload': {'cart': cart, 'customer_code': customer.pk if selected else '', 'submission_key': str(uuid.uuid4()), 'version': '0'}})
    create='/don-hang/tao/'
    pick='/don-hang/chon-san-pham/'
    detail='/don-hang/DH00130/'
    edit=detail+'sua/'
    listing='/don-hang/tra-cuu/'
    capture('F1.1', client.get(create))
    capture('F1.2', client.get(create), customer_search='Nguyễn Văn Hải')
    draft(selected=True)
    capture('F1.3', client.get(create))
    Draft.objects.filter(user=actor).delete()
    capture('F1.4', client.get(create), customer_search='Trần Thị Bé')
    draft('{"MUC02":"10","MUC03":"1"}', True)
    capture('F1.5', client.get(pick), product_query='Mực khô')
    draft('{"MUC02":"0"}', True)
    capture('F1.6', client.post(pick, {'cart':'{"MUC02":"0"}'}), product_query='Mực khô', invalid_picker=True)
    draft('{"MUC02":"2","MUC03":"1"}', True)
    capture('F1.7', client.get(create))
    capture('F1.8', client.post(create, {}))
    data={'customer_code':customer.pk,'cart':'{"MUC02":"2","MUC03":"1"}','submission_key':str(uuid.uuid4())}
    with patch('orders.services.create_order', side_effect=DatabaseError):
        capture('F1.9', client.post(create,data))
    with transaction.atomic():
        capture('F1.10', client.post(create,data,follow=True))
        transaction.set_rollback(True)
    Draft.objects.filter(user=actor).delete()
    capture('F2.1', client.get(edit))
    capture('F2.2', client.get(edit), edit_line=True)
    capture('F2.3', client.get(edit), edit_line=True, edit_quantity='10')
    capture('F2.4', client.get(edit), edit_line=True, edit_quantity='0')
    capture('F2.5', client.get('/don-hang/DH00129/sua/',follow=True))
    with patch('orders.services.update_order', side_effect=DatabaseError):
        capture('F2.6', client.post(edit, {'cart':'{"MUC02":"10","MUC03":"1"}','version':'0'}), edit_line=True)
    with transaction.atomic():
        capture('F2.7', client.post(edit, {'cart':'{"MUC02":"10","MUC03":"1"}','version':'0'},follow=True))
        transaction.set_rollback(True)
    capture('F3.1', client.get('/don-hang/DH00129/delete/'))
    capture('F3.2', client.get(detail+'delete/?q=Nguyễn+Văn+Hải'))
    with patch('orders.services.delete_order', side_effect=DatabaseError):
        capture('F3.3', client.post(detail+'delete/?q=Nguyễn+Văn+Hải',{'confirm':'1'}))
    with transaction.atomic():
        capture('F3.4', client.post(detail+'delete/?q=Nguyễn+Văn+Hải',{'confirm':'1'},follow=True))
        transaction.set_rollback(True)
    capture('F4.1', client.get(listing))
    capture('F4.2', client.get(listing), dropdown=True)
    capture('F4.3', client.get(listing, {'q':customer.name}))
    capture('F4.4', client.get(detail))
    capture('F4.5', client.get(listing, {'start':'05/11/2026','end':'01/11/2026'}))
    capture('F4.6', client.get(listing, {'q':'DH00999'}))
    with patch('orders.views.order_list_context',side_effect=DatabaseError):
        capture('F4.7', client.get(listing))
    capture('F5.1', client.get(detail+'pay/'))
    with transaction.atomic():
        capture('F5.2', client.post(detail+'pay/',{'confirm':'1'},follow=True))
        transaction.set_rollback(True)
    with patch('orders.services.pay_order',side_effect=DatabaseError):
        capture('F5.3', client.post(detail+'pay/',{'confirm':'1'}))
    capture('F', client.get('/don-hang/'))
    (root/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False),encoding='utf-8')
    print(f'Rendered {len(manifest)} order screens.')
finally:
    teardown_databases(database,verbosity=0)
