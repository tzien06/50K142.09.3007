"""Consistent online SQLite backups; no shell commands or additional packages."""
import hashlib
from contextlib import closing
import json
import os
from pathlib import Path
import sqlite3
import tempfile
from uuid import uuid4
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import connections
from django.db.backends.sqlite3._functions import register as register_sqlite_functions
from django.utils import timezone


class Command(BaseCommand):
    help = 'Sao lưu SQLite bằng backup API, kiểm tra tính toàn vẹn và tạo SHA-256.'

    def add_arguments(self, parser):
        parser.add_argument('--database', default='default')
        parser.add_argument('--output-dir', default=str(settings.BASE_DIR / 'backups'))
        parser.add_argument('--keep', type=int, default=0, help='Số bản giữ lại; 0 giữ tất cả. Chỉ xóa file do lệnh này tạo.')

    def handle(self, *args, **options):
        if options['keep'] < 0:
            raise CommandError('--keep phải lớn hơn hoặc bằng 0.')
        try:
            config = connections[options['database']].settings_dict
        except Exception as error:
            raise CommandError('Không tìm thấy cấu hình CSDL.') from error
        if config['ENGINE'] != 'django.db.backends.sqlite3':
            raise CommandError('Lệnh này chỉ sao lưu SQLite; CSDL khác cần công cụ sao lưu tương ứng.')
        source = Path(config['NAME']).resolve()
        if not source.is_file():
            raise CommandError('CSDL SQLite phải là file có sẵn, không phải :memory:.')
        target_dir = Path(options['output_dir']).resolve()
        temporary = None
        try:
            target_dir.mkdir(parents=True, exist_ok=True)
            stamp = timezone.now().strftime('%Y%m%dT%H%M%S%fZ')
            destination = target_dir / f'nt-seafood-{stamp}-{uuid4().hex[:8]}.sqlite3'
            descriptor, temporary = tempfile.mkstemp(prefix='.nt-backup-', suffix='.part', dir=target_dir)
            os.close(descriptor)
            with closing(sqlite3.connect(source.as_uri() + '?mode=ro', uri=True, timeout=30)) as original:
                with closing(sqlite3.connect(temporary)) as backup:
                    original.backup(backup, pages=128, sleep=.01)
                    register_sqlite_functions(backup)
                    if backup.execute('PRAGMA quick_check').fetchone() != ('ok',):
                        raise CommandError('Bản sao không vượt qua kiểm tra tính toàn vẹn.')
            checksum = hashlib.sha256(Path(temporary).read_bytes()).hexdigest()
            os.replace(temporary, destination)
            temporary = None
            metadata = {'created_at': timezone.now().isoformat(), 'database': options['database'], 'file': destination.name,
                        'bytes': destination.stat().st_size, 'sha256': checksum, 'check': 'ok'}
            destination.with_suffix('.json').write_text(json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
            keep = options['keep']
            if keep:
                backups = sorted((path for path in target_dir.glob('nt-seafood-*.sqlite3') if not path.is_symlink()), reverse=True)
                for old in backups[keep:]:
                    if old.resolve().parent != target_dir or old.resolve() == source:
                        continue
                    # Only delete a backup with its own matching manifest, never an arbitrary DB.
                    manifest = old.with_suffix('.json')
                    try:
                        record = json.loads(manifest.read_text(encoding='utf-8'))
                    except (OSError, ValueError):
                        continue
                    if record.get('file') == old.name and record.get('check') == 'ok':
                        old.unlink()
                        manifest.unlink()
            self.stdout.write(self.style.SUCCESS(f'Đã sao lưu: {destination}'))
            self.stdout.write(f'SHA-256: {checksum}')
        except (sqlite3.Error, OSError) as error:
            raise CommandError('Sao lưu thất bại; CSDL nguồn không thay đổi.') from error
        finally:
            if temporary:
                Path(temporary).unlink(missing_ok=True)
