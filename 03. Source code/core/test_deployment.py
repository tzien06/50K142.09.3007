"""Deployment configuration and bootstrap checks; never touch the live database."""
from io import StringIO
import os
from pathlib import Path
import re
import runpy
from tempfile import TemporaryDirectory
from unittest.mock import patch

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import Client, SimpleTestCase, TestCase, override_settings
from accounts.models import Role, User
from catalog.models import Product
from core.management.commands.bootstrap_prod import bootstrap_reference_data
from customers.models import Customer, CustomerGroup
from inventory.models import Stock
from orders.models import Order

TEST_SECRET = 'public-test-value-only-no-real-secret-' + 'AbcDef0123456789' * 3
OWNER = {'OWNER_PHONE':'0900000089', 'OWNER_PASSWORD':'Test-only-bootstrap@63728'}


class DeploymentSettingsTests(SimpleTestCase):
    def load(self, **values):
        with patch.dict(os.environ, values, clear=True), patch('dotenv.load_dotenv') as loader:
            result = runpy.run_path(str(settings.BASE_DIR / 'config/settings.py'))
            loader.assert_called_once_with(settings.BASE_DIR / '.env', override=False)
            return result

    def test_local_defaults_remain_http_sqlite(self):
        config = self.load()
        self.assertTrue(config['DEBUG'])
        self.assertIn('localhost', config['ALLOWED_HOSTS'])
        self.assertFalse(config['SECURE_SSL_REDIRECT'])
        self.assertFalse(config['SESSION_COOKIE_SECURE'])
        self.assertFalse(config['CSRF_COOKIE_SECURE'])
        self.assertIsNone(config['SECURE_PROXY_SSL_HEADER'])
        self.assertEqual(config['SECURE_HSTS_SECONDS'], 0)
        self.assertEqual(Path(config['DATABASES']['default']['NAME']), settings.BASE_DIR / 'db.sqlite3')
        config = self.load(DEBUG='True', HTTPS_ENABLED='True', SECURE_SSL_REDIRECT='True')
        self.assertFalse(config['SECURE_SSL_REDIRECT'])

    def test_production_https_and_explicit_proxy_trust(self):
        values = {'DEBUG':'False', 'SECRET_KEY':TEST_SECRET, 'ALLOWED_HOSTS':' class.example.edu, localhost, ',
                  'CSRF_TRUSTED_ORIGINS':' https://class.example.edu, ', 'HTTPS_ENABLED':'True'}
        config = self.load(**values)
        self.assertEqual(config['ALLOWED_HOSTS'], ['class.example.edu', 'localhost'])
        self.assertEqual(config['CSRF_TRUSTED_ORIGINS'], ['https://class.example.edu'])
        for key in ['SESSION_COOKIE_SECURE', 'CSRF_COOKIE_SECURE', 'SECURE_SSL_REDIRECT']:
            self.assertTrue(config[key])
        self.assertEqual(config['SECURE_HSTS_SECONDS'], 3600)
        self.assertFalse(config['SECURE_HSTS_INCLUDE_SUBDOMAINS'])
        self.assertFalse(config['SECURE_HSTS_PRELOAD'])
        self.assertIsNone(config['SECURE_PROXY_SSL_HEADER'])
        config = self.load(**values, TRUST_PROXY_SSL_HEADER='True', SECURE_HSTS_SECONDS='0')
        self.assertEqual(config['SECURE_PROXY_SSL_HEADER'], ('HTTP_X_FORWARDED_PROTO', 'https'))
        self.assertEqual(config['SECURE_HSTS_SECONDS'], 0)
        self.assertIn('CompressedManifestStaticFilesStorage', config['STORAGES']['staticfiles']['BACKEND'])

    def test_invalid_or_unsafe_production_configuration_fails(self):
        valid = {'DEBUG':'False', 'SECRET_KEY':TEST_SECRET, 'ALLOWED_HOSTS':'class.example.edu'}
        for invalid in [{'SECRET_KEY':''}, {'SECRET_KEY':'replace-with-example'}, {'ALLOWED_HOSTS':'*'},
                        {'ALLOWED_HOSTS':''}, {'DEBUG':'typo'}, {'SECURE_SSL_REDIRECT':'True'},
                        {'DATABASE_URL':'postgresql://user:password@localhost/example'}]:
            with self.subTest(values=tuple(invalid)), self.assertRaises(ImproperlyConfigured):
                self.load(**{**valid, **invalid})

    def test_legacy_variables_and_sqlite_disk_url(self):
        config = self.load(DJANGO_DEBUG='0', DJANGO_SECRET_KEY=TEST_SECRET, DJANGO_ALLOWED_HOSTS='class.example.edu',
                           DATABASE_URL='sqlite:////persistent/nt-seafood.sqlite3')
        self.assertFalse(config['DEBUG'])
        self.assertEqual(config['DATABASES']['default']['NAME'], '/persistent/nt-seafood.sqlite3')
        config = self.load(DEBUG='True', DJANGO_DEBUG='0', DATABASE_URL='')
        self.assertTrue(config['DEBUG'])
        self.assertEqual(Path(config['DATABASES']['default']['NAME']), settings.BASE_DIR / 'db.sqlite3')


class BootstrapDeploymentTests(TestCase):
    def bootstrap(self, **values):
        with patch.dict(os.environ, {**OWNER, **values}):
            call_command('bootstrap_prod', stdout=StringIO())

    def test_repeat_preserves_owner_password_and_creates_no_sales_data(self):
        self.bootstrap()
        owner = User.objects.get(pk=OWNER['OWNER_PHONE'])
        original_hash = owner.password
        self.assertTrue(owner.check_password(OWNER['OWNER_PASSWORD']))
        self.assertEqual(owner.role_id, Role.OWNER)
        self.assertTrue(owner.is_active)
        self.bootstrap(OWNER_PASSWORD='Changed-but-must-not-apply@76321')
        owner.refresh_from_db()
        self.assertEqual(owner.password, original_hash)
        self.assertEqual((Role.objects.count(), CustomerGroup.objects.count(), User.objects.count()), (3,4,1))
        for model in [Product, Stock, Customer, Order]:
            self.assertEqual(model.objects.count(), 0)

    def test_missing_invalid_or_weak_credentials_roll_back(self):
        for values in [{'OWNER_PHONE':''}, {'OWNER_PASSWORD':''}, {'OWNER_PHONE':'123'}, {'OWNER_PASSWORD':'123'}]:
            with self.subTest(values=tuple(values)), self.assertRaises(CommandError):
                self.bootstrap(**values)
            self.assertEqual(User.objects.count(), 0)
            self.assertEqual(Role.objects.count(), 0)

    def test_collision_does_not_promote_employee_or_reactivate_owner(self):
        bootstrap_reference_data()
        user = User.objects.create_user(OWNER['OWNER_PHONE'], 'Existing@71652', full_name='Existing', role_id=Role.SALES)
        before = user.password
        with self.assertRaises(CommandError):
            self.bootstrap()
        user.refresh_from_db()
        self.assertEqual((user.password, user.role_id), (before, Role.SALES))
        user.role_id = Role.OWNER
        user.is_active = False
        user.save()
        self.bootstrap()
        user.refresh_from_db()
        self.assertFalse(user.is_active)
        self.assertEqual(user.password, before)


class ProductionHttpSmokeTests(TestCase):
    def test_login_csrf_hashed_static_https_redirect_and_bad_host(self):
        with patch.dict(os.environ, OWNER):
            call_command('bootstrap_prod', stdout=StringIO())
        storage = {'default':{'BACKEND':'django.core.files.storage.FileSystemStorage'},
                   'staticfiles':{'BACKEND':'whitenoise.storage.CompressedManifestStaticFilesStorage'}}
        with TemporaryDirectory() as directory, override_settings(
            DEBUG=False, ALLOWED_HOSTS=['testserver'], SECRET_KEY=TEST_SECRET, STATIC_ROOT=directory,
            STORAGES=storage, SECURE_SSL_REDIRECT=True, SESSION_COOKIE_SECURE=True, CSRF_COOKIE_SECURE=True,
            SECURE_HSTS_SECONDS=3600, SECURE_PROXY_SSL_HEADER=('HTTP_X_FORWARDED_PROTO','https'),
        ):
            call_command('collectstatic', interactive=False, verbosity=0, stdout=StringIO())
            client = Client(enforce_csrf_checks=True)
            self.assertEqual(client.get('/dang-nhap/').status_code, 301)
            self.assertEqual(client.get('/dang-nhap/', secure=True, HTTP_HOST='untrusted.example').status_code, 400)
            login = client.get('/dang-nhap/', secure=True)
            self.assertEqual(login.status_code, 200)
            html = login.content.decode()
            css = re.search(r'href="(/static/css/theme\.[a-f0-9]+\.css)"', html).group(1)
            static = client.get(css, secure=True)
            self.assertEqual(static.status_code, 200)
            self.assertIn('text/css', static['Content-Type'])
            self.assertIn(b'--brand', b''.join(static.streaming_content))
            self.assertTrue(client.cookies['csrftoken']['secure'])
            self.assertIn('max-age=3600', login['Strict-Transport-Security'])
            self.assertEqual(client.post('/dang-nhap/', {'phone':OWNER['OWNER_PHONE'], 'password':OWNER['OWNER_PASSWORD']}, secure=True).status_code, 403)
            token = re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', html).group(1)
            result = client.post('/dang-nhap/', {'phone':OWNER['OWNER_PHONE'], 'password':OWNER['OWNER_PASSWORD'],
                                                'csrfmiddlewaretoken':token}, secure=True, HTTP_ORIGIN='https://testserver')
            self.assertEqual(result.status_code, 302)
            self.assertTrue(client.cookies['sessionid']['secure'])
            self.assertEqual(client.get('/', secure=True).status_code, 200)
            self.assertEqual(client.get('/', HTTP_X_FORWARDED_PROTO='https').status_code, 200)
