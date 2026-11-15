"""Prepare committed baseline fixtures under ignored artifacts, never the live DB."""
from pathlib import Path
from io import BytesIO
import os
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
baseline = ROOT / 'artifacts/refactor-10c/baseline'
baseline.mkdir(parents=True, exist_ok=True)
archive = subprocess.check_output(['git', 'archive', '--format=zip', 'HEAD'], cwd=ROOT)
with zipfile.ZipFile(BytesIO(archive)) as bundle:
    for info in bundle.infolist():
        target = (baseline / info.filename).resolve()
        if not target.is_relative_to(baseline.resolve()):
            raise ValueError('Unsafe archive path')
    bundle.extractall(baseline)
environment = os.environ.copy()
environment.update(DEBUG='True', DATABASE_URL='', PYTHONIOENCODING='utf-8')
for group in ['foundation', 'catalog', 'accounts', 'customers', 'inventory', 'orders', 'reports']:
    subprocess.run([sys.executable, 'tools/render_' + group + '_review.py'],
                   cwd=baseline, env=environment, check=True)
