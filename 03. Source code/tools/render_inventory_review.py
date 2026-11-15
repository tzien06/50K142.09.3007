"""Render E/G reference states through real views against an isolated database."""
import os
import sys
import json
from pathlib import Path
from io import StringIO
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
from datetime import datetime
from accounts.models import User
from inventory.models import Stock
from catalog.models import Product

setup_test_environment()
database = setup_databases(verbosity=0, interactive=False)
root = Path('artifacts/inventory')
root.mkdir(parents=True, exist_ok=True)
manifest = []
try:
    call_command('seed_demo', stdout=StringIO())
    # The illustrated E/G screens use the same six squid products.
    Product.objects.exclude(code__startswith='MUC').update(status='Ngừng kinh doanh')
    Stock.objects.update(updated_at=timezone.make_aware(datetime(2026, 11, 1, 9, 30)))
    client = Client()
    client.force_login(User.objects.get(role_id='CH'))
    def capture(prefix, response, **state):
        source = next(Path('docs/screens').glob(prefix + '_*.png'))
        (root / (source.stem + '.html')).write_bytes(response.content)
        manifest.append({'name': source.stem, **state})
    e = '/ton-kho/xem/'
    g = '/ton-kho/tra-cuu/'
    c = '/ton-kho/cap-nhat/'
    u = c + 'MUC02/'
    capture('E1', client.get(e))
    capture('E2', client.get(e, {'all': '1'}))
    capture('E3', client.get(e, {'q': 'Mực khô 11–15 con'}))
    with patch('inventory.views.stock_rows', side_effect=DatabaseError):
        capture('E4', client.get(e, {'q': 'Mực khô 11–15 con'}))
    capture('E5', client.get(e, {'search': '1'}))
    capture('E6', client.get(e, {'q': '@#$'}))
    capture('E7', client.get(e, {'q': 'Mực khô 99'}))
    capture('G1.1', client.get(g))
    capture('G1.2', client.get(g), dropdown=True)
    capture('G1.3', client.get(g, {'product': 'MUC02'}))
    capture('G1.4', client.get(g, {'status': 'Sắp hết'}))
    capture('G1.5', client.get(g, {'q': 'Mực khô'}))
    with patch('inventory.views.stock_rows', side_effect=DatabaseError):
        capture('G1.6', client.get(g, {'q': 'Mực khô'}))
        capture('G1.8', client.get(g))
    capture('G1.7', client.get(g, {'q': 'Mực khô 99'}))
    capture('G1.9', client.get(g, {'search': '1'}))
    capture('G1.10', client.get(g, {'q': '@#$%'}))
    capture('G2.1', client.get(c))
    capture('G2.2', client.get(c, {'q': 'Mực khô 11–15 con'}))
    capture('G2.3', client.get(u))
    note = 'Nhập thêm từ lô hàng ngày 01/11/2026.\nLô hàng đánh từ người dân.'
    capture('G2.4', client.get(u), input_values={'quantity': '10', 'note': note})
    response = client.post(u, {'quantity': '10'})
    capture('G2.5', response)
    with transaction.atomic():
        token = response.context['token']
        capture('G2.6', client.post(u, {'quantity': '10', 'confirm': '1', 'token': token}, follow=True))
        transaction.set_rollback(True)
    with patch('inventory.views.stock_rows', side_effect=DatabaseError):
        capture('G2.7', client.get(c))
    capture('G2.8', client.get(c, {'q': '@#$'}))
    capture('G2.9', client.get(c, {'q': 'Mực xyz'}))
    capture('G2.10', client.post(u, {'quantity': '-5'}))
    response = client.post(u, {'quantity': '10', 'note': note})
    with patch('inventory.services.receive', side_effect=DatabaseError):
        capture('G2.11', client.post(u, {'quantity': '10', 'note': note, 'confirm': '1', 'token': response.context['token']}))
    capture('G', client.get('/ton-kho/'))
    (root / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False), encoding='utf-8')
    print(f'Rendered {len(manifest)} inventory states.')
finally:
    teardown_databases(database, verbosity=0)
