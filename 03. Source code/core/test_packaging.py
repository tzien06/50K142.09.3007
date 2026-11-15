"""Submission packaging gates also run from an extracted ZIP without Git."""
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile
from django.test import SimpleTestCase
from tools.package_submission import allowed, select_files, build_archive, verify_archive, scan_text


class SubmissionPackagingTests(SimpleTestCase):
    def test_allowlist_excludes_sensitive_paths_and_accepts_required_source(self):
        for name in ['.env','.git/config','.venv/pyvenv.cfg','core/__pycache__/models.pyc',
                     'db.sqlite3','data/customer.db','artifacts/private.json','backups/db.sqlite3',
                     '.browser-profile/Cookies','dist/archive.zip','docs/debug.log','../README.md',
                     '/absolute/README.md','docs/../README.md','core\\models.py']:
            self.assertFalse(allowed(name), name)
        for name in ['.env.example','.python-version','manage.py','requirements.txt',
                     'core/models.py','orders/migrations/0001_initial.py','core/test_integration.py',
                     'templates/base.html','static/js/money-input.js','docs/screens/H1.png',
                     'docs/submission/13-FINAL-SUBMISSION-REPORT.md','scripts/start_test.ps1']:
            self.assertTrue(allowed(name), name)

    def test_archive_manifest_hashes_and_excluded_working_files(self):
        with TemporaryDirectory() as directory:
            root=Path(directory)
            (root/'README.md').write_text('Demo instructions',encoding='utf-8')
            (root/'.env').write_text('DO_NOT_PACKAGE=private',encoding='utf-8')
            (root/'db.sqlite3').write_bytes(b'not real business data')
            selected,excluded,findings=select_files(root,['README.md','.env','db.sqlite3'])
            self.assertEqual(selected,['README.md'])
            self.assertEqual(set(excluded),{'.env','db.sqlite3'})
            self.assertEqual(findings,[])
            target=root/'output.zip'
            result=build_archive(root,target,selected,{'purpose':'test'})
            self.assertEqual(result['source_files'],1)
            self.assertEqual(result['zip_members'],2)
            with zipfile.ZipFile(target) as archive:
                self.assertNotIn('NT_Dried_Seafood/.env',archive.namelist())
            with zipfile.ZipFile(target,'a') as archive:
                archive.writestr('NT_Dried_Seafood/.env','not allowed')
            with self.assertRaises(ValueError):
                verify_archive(target)

    def test_secret_scan_reports_categories_without_echoing_secret(self):
        fake='ghp_' + 'A1b2C3d4E5f6G7h8I9j0K1l2M3n4O5p6'
        findings=scan_text('core/example.py',('token = '+repr(fake)).encode())
        self.assertEqual(findings,[{'file':'core/example.py','category':'github-token'}])
        self.assertNotIn(fake,str(findings))
        self.assertEqual(scan_text('core/example.py',b'PASSWORD = "Demo@12345"'),[])
        self.assertEqual(scan_text('core/example.py',b'SECRET_KEY = "public-test-value-only"'),[])
        self.assertEqual(scan_text('docs/screens/disguised.png',b'SQLite format 3\x00demo'),
                         [{'file':'docs/screens/disguised.png','category':'sqlite-content'}])

    def test_modified_source_bytes_fail_integrity_verification(self):
        with TemporaryDirectory() as directory:
            root=Path(directory);(root/'README.md').write_text('Original',encoding='utf-8')
            original=root/'original.zip';build_archive(root,original,['README.md'],{})
            damaged=root/'damaged.zip'
            with zipfile.ZipFile(original) as source,zipfile.ZipFile(damaged,'w') as target:
                for name in source.namelist():
                    target.writestr(name,b'Changed' if name.endswith('/README.md') else source.read(name))
            with self.assertRaisesRegex(ValueError,'checksum'):
                verify_archive(damaged)
