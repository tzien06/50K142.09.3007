"""Run production checks using public test credentials and a temporary SQLite DB.

Does not migrate, bootstrap, deploy, or open the real application database.
"""
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
PUBLIC_TEST_SECRET = 'public-deploy-check-only-not-a-production-secret-Abc0123456789-XYZ'


def main():
    output = ROOT / 'artifacts/deployment'
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='nt-deploy-check-') as directory:
        environment = os.environ.copy()
        environment.update({
            'DEBUG':'False', 'SECRET_KEY':PUBLIC_TEST_SECRET,
            'ALLOWED_HOSTS':'class.example.edu,localhost',
            'CSRF_TRUSTED_ORIGINS':'https://class.example.edu',
            'DATABASE_URL':'sqlite:///' + (Path(directory) / 'check.sqlite3').as_posix(),
            'HTTPS_ENABLED':'True', 'SECURE_SSL_REDIRECT':'True',
            'SECURE_HSTS_SECONDS':'3600', 'SECURE_HSTS_INCLUDE_SUBDOMAINS':'False',
            'SECURE_HSTS_PRELOAD':'False', 'TRUST_PROXY_SSL_HEADER':'True',
            'STATIC_ROOT':str(ROOT / 'staticfiles'), 'PYTHONIOENCODING':'utf-8',
        })
        for name, arguments in [
            ('collectstatic', ['collectstatic','--noinput']),
            ('check-deploy', ['check','--deploy']),
        ]:
            result = subprocess.run([sys.executable, str(ROOT / 'manage.py'), *arguments],
                                    cwd=ROOT, env=environment, capture_output=True, text=True, encoding='utf-8')
            log = result.stdout + result.stderr
            (output / f'{name}.log').write_text(log, encoding='utf-8')
            print(f'{name}: exit {result.returncode}')
            print(log)
            if result.returncode:
                return result.returncode
        # Exercise WhiteNoise with the production manifest, without opening DB.
        smoke = '''
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()
from django.contrib.staticfiles.storage import staticfiles_storage
from django.test import Client
from pathlib import Path
client = Client()
for name in ['http.js', 'form-drafts.js', 'order-drafts.js', 'money-input.js', 'date-input.js', 'orders.js']:
    url = staticfiles_storage.url('js/' + name)
    response = client.get(url, secure=True, HTTP_HOST='class.example.edu')
    assert response.status_code == 200, (url, response.status_code)
    body = b''.join(response.streaming_content) if response.streaming else response.content
    assert body == (Path('static/js') / name).read_bytes(), name
    response.close()
    print('PASS WhiteNoise HTTPS manifest asset ' + name)
'''
        result = subprocess.run([sys.executable, '-c', smoke], cwd=ROOT,
                                env=environment, capture_output=True, text=True, encoding='utf-8')
        log = result.stdout + result.stderr
        (output / 'static-http.log').write_text(log, encoding='utf-8')
        print(f'static-http: exit {result.returncode}')
        print(log)
        if result.returncode:
            return result.returncode
    return 0


if __name__ == '__main__':
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8')
    raise SystemExit(main())
