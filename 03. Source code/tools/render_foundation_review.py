"""H/I visual states using isolated Django test database, never live drafts."""
import os
import sys
import json
from pathlib import Path
from io import StringIO
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
os.environ.setdefault('DJANGO_SETTINGS_MODULE','config.settings')
import django
django.setup()
from django.core.management import call_command
from django.db import DatabaseError
from django.test import Client
from django.test.utils import setup_databases,teardown_databases,setup_test_environment
from accounts.models import User
from core.models import Draft

setup_test_environment()
database=setup_databases(verbosity=0,interactive=False)
root=Path('artifacts/foundation')
root.mkdir(parents=True,exist_ok=True)
manifest=[]
try:
    call_command('seed_demo',stdout=StringIO())
    client=Client()
    def capture(prefix,response,**state):
        source=next(Path('docs/screens').glob(prefix+'_*.png'))
        (root/(source.stem+'.html')).write_bytes(response.content)
        manifest.append({'name':source.stem,**state})
    capture('H1.1',client.get('/dang-nhap/'))
    capture('H1.2',client.post('/dang-nhap/',{}))
    capture('H1.3',client.post('/dang-nhap/',{'phone':'0912345678','password':'badpass'}),input_values={'password':'12345678'})
    for role,home,logout in [('CH','H1.4','I1.1'),('KHO','H1.5','I1.2'),('BH','H1.6','I1.3')]:
        client.force_login(User.objects.get(role_id=role))
        capture(home,client.get('/'))
        capture(logout,client.get('/dang-xuat/'))
    owner=User.objects.get(role_id='CH')
    client.force_login(owner)
    Draft.objects.create(user=owner,form_key='orders',payload={'cart':'{"MUC02":"2"}','customer_code':'KH00000001'})
    capture('I2.1',client.get('/dang-xuat/'))
    with patch('accounts.views.AuditLog.objects.create',side_effect=DatabaseError):
        capture('I2.2',client.post('/dang-xuat/',{'action':'confirm'}))
    capture('I2.4',client.post('/dang-xuat/',{'action':'cancel'},follow=True))
    capture('I2.3',client.post('/dang-xuat/',{'action':'confirm'},follow=True))
    (root/'manifest.json').write_text(json.dumps(manifest,ensure_ascii=False),encoding='utf-8')
    print(f'Rendered {len(manifest)} H/I states.')
finally:
    teardown_databases(database,verbosity=0)
