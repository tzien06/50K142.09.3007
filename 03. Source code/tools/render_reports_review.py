"""Render every C.* design state through real views against an isolated database."""
import os
import sys
import json
from pathlib import Path
from datetime import date, datetime
from unittest.mock import patch
from decimal import Decimal
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
import django
django.setup()
from django.test import Client
from django.test.utils import setup_test_environment, setup_databases, teardown_databases
from django.db import transaction, DatabaseError
from django.utils import timezone
from accounts.models import User
from catalog.models import Product
from customers.models import Customer
from customers.forms import GROUPS
from core.management.commands.bootstrap_prod import bootstrap_reference_data
from orders.models import Order, OrderItem

setup_test_environment()
database=setup_databases(verbosity=0,interactive=False)
root=Path('artifacts/reports')
root.mkdir(parents=True,exist_ok=True)
manifest=[]
try:
    bootstrap_reference_data()
    owner=User.objects.create_user('0900000001','Demo@12345',full_name='Chủ cửa hàng',role_id='CH')
    Customer.objects.create(code='KH00000001',name='Khách báo cáo',phone='0912345678',group_id='LE')
    for code,name in [('CA001','Cá đét'),('CA002','Cá bò'),('MUC01','Mực khô')]:
        Product.objects.create(code=code,name=name,cost_price=1,retail_price=1,wholesale_price=1,loyal_retail_price=1,loyal_wholesale_price=1,wholesale_threshold=2)
    for number,(group,product,revenue,cost) in enumerate([('LE','CA001',20400000,14800000),('LE','MUC01',12000000,8900000),('LETT','CA001',9600000,6700000),('SI','CA001',28500000,20300000),('SI','CA002',14000000,10500000)],1):
        order=Order.objects.create(code=f'DH{number:05}',total=revenue,customer_id='KH00000001',customer_group_id=group,customer_group_name=dict(GROUPS)[group],created_by=owner,status='Đã hoàn tất')
        Order.objects.filter(pk=order.pk).update(created_at=timezone.make_aware(datetime(2026,10,15,10)))
        OrderItem.objects.create(order=order,product_id=product,quantity=100,sale_price=Decimal(revenue)/100,cost_price_at_sale=Decimal(cost)/100,subtotal=revenue)
    client=Client()
    client.force_login(owner)
    def capture(prefix,response,**state):
        source=next(Path('docs/screens').glob(prefix+'_*.png'))
        (root/(source.stem+'.html')).write_bytes(response.content)
        manifest.append({'name':source.stem,**state})
    with patch('reports.forms.timezone.localdate',return_value=date(2026,10,15)):
        capture('C.01',client.get('/bao-cao/'))
        capture('C.02',client.get('/bao-cao/',{'period':'week'}))
        capture('C.03',client.get('/bao-cao/',{'period':'quarter'}))
        capture('C.04',client.get('/bao-cao/',{'period':'custom','start':'01/10/2026','end':'31/10/2026'}))
        capture('C.05',client.get('/bao-cao/',{'period':'month','product':'CA001'}),dropdown='product')
        capture('C.06',client.get('/bao-cao/',{'period':'month','product':'CA001','group':'SI'}),dropdown='group')
        capture('C.07',client.get('/bao-cao/',{'period':'month','product':'CA001','group':'SI'}))
        response=client.get('/bao-cao/ket-qua/',{'period':'month'})
        capture('C.08',response)
        capture('C.09',response,export=True)
        (root/'reference.xlsx').write_bytes(client.get('/bao-cao/excel/',{'period':'month'}).content)
        with transaction.atomic():
            Order.objects.update(status='Đang xử lý')
            capture('C.10',client.get('/bao-cao/ket-qua/',{'period':'month'}))
            transaction.set_rollback(True)
        capture('C.11',client.post('/bao-cao/huy/',follow=True))
    (root/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False),encoding='utf-8')
    print(f'Rendered {len(manifest)} report states.')
finally:
    teardown_databases(database,verbosity=0)
