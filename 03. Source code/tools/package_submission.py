"""Build a reviewed source archive, never a recursive workspace snapshot.

Only tracked, allowlisted source/docs plus explicitly named Prompt 11 additions
are eligible. Reports contain paths/categories, never matched secret values.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import zipfile

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_ROOT = 'NT_Dried_Seafood'
ZIP_NAME = 'NT_Dried_Seafood_Final_Submission.zip'
ROOT_FILES = {'.env.example','.gitignore','.python-version','AGENTS.md','README.md','manage.py','requirements.txt'}
PYTHON_ROOTS = {'accounts','catalog','config','core','customers','inventory','orders','reports'}
EXTENSIONS = {
    'templates':{'.html'}, 'static':{'.css','.js','.svg','.png','.jpg','.jpeg','.webp','.ico','.woff','.woff2','.ttf'},
    'docs':{'.md','.png','.svg'}, 'tools':{'.py','.mjs'}, 'scripts':{'.ps1','.sh'},
}
ADDITIONS = {
    'tools/package_submission.py', 'core/test_packaging.py',
    'docs/submission/11-DEMO-SCRIPT.md',
    'docs/submission/12-SUBMISSION-MANIFEST.md',
    'docs/submission/13-FINAL-SUBMISSION-REPORT.md',
}
DENIED_PARTS = {'.git','.venv','venv','__pycache__','.browser-profile','node_modules',
                'backups','artifacts','dist','staticfiles','.pytest_cache'}
SECRET_PATTERNS = {
    'private-key':r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    'github-token':r'\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{30,})\b',
    'aws-access-key':r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
    'openai-token':r'\bsk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{32,}\b',
    'url-credentials':r'https?://[^\s/@:]+:[^\s/@]+@',
}


def allowed(name):
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts or '\\' in name or not path.parts:
        return False
    if any(part.lower() in DENIED_PARTS or part.lower().startswith('.venv') for part in path.parts):
        return False
    if path.name.startswith('.env'):
        return name == '.env.example'
    if name in ROOT_FILES:
        return True
    suffix = path.suffix.lower()
    if path.parts[0] in PYTHON_ROOTS:
        return suffix == '.py'
    return suffix in EXTENSIONS.get(path.parts[0], set())


def scan_text(name, data):
    if data.startswith(b'SQLite format 3\x00'):
        return [{'file':name,'category':'sqlite-content'}]
    if data.lstrip().startswith(b'-----BEGIN') and b'PRIVATE KEY-----' in data[:100]:
        return [{'file':name,'category':'private-key'}]
    if PurePosixPath(name).suffix.lower() not in {'.py','.mjs','.js','.md','.html','.css','.ps1','.sh'} and name != '.env.example':
        return []
    text = data.decode('utf-8-sig')
    issues = [{'file':name,'category':category} for category, pattern in SECRET_PATTERNS.items() if re.search(pattern,text)]
    # Literal secret/password assignments need explicit classification. Environment
    # lookups, Django fields and generated test values are not literal credentials.
    pattern = r'''(?im)^\s*([A-Za-z_]*(?:SECRET_KEY|PASSWORD|API_KEY|ACCESS_TOKEN)[A-Za-z_]*)\s*=\s*["']([^"'\n]+)["']'''
    for match in re.finditer(pattern,text):
        key,value = match.groups()
        public = (value == 'Demo@12345' or value.startswith(('development-only-', 'public-test-',
                  'public-deploy-check-', 'Test-only-', 'test-only-', 'replace-', '<')))
        if not public:
            issues.append({'file':name,'category':'literal-credential-review','variable':key})
    return issues


def select_files(root, candidates):
    selected, excluded, findings = [], [], []
    root = root.resolve()
    for name in sorted(set(candidates)):
        if not allowed(name):
            excluded.append(name)
            continue
        path = root / name
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            findings.append({'file':name,'category':'symlink-or-outside-root'})
            continue
        if not path.is_file():
            findings.append({'file':name,'category':'missing-source'})
            continue
        data = path.read_bytes()
        findings.extend(scan_text(name,data))
        selected.append(name)
    return selected,excluded,findings


def build_archive(root, destination, names, metadata):
    records=[]
    destination.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(destination,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for name in names:
            data=(root/name).read_bytes()
            archive.writestr(ARCHIVE_ROOT+'/'+name,data)
            records.append({'path':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
        manifest={'archive_root':ARCHIVE_ROOT,**metadata,'files':records,
                  'note':'Hashes cover source files; this generated manifest does not hash itself.'}
        archive.writestr(ARCHIVE_ROOT+'/SUBMISSION-FILES.json',json.dumps(manifest,ensure_ascii=False,indent=2))
    return verify_archive(destination,names)


def verify_archive(destination, expected=None):
    with zipfile.ZipFile(destination) as archive:
        if archive.testzip() is not None:
            raise ValueError('ZIP CRC verification failed')
        names=archive.namelist()
        if len(names)!=len(set(names)):
            raise ValueError('Duplicate ZIP members')
        prefix=ARCHIVE_ROOT+'/'
        for name in names:
            if not name.startswith(prefix) or '..' in PurePosixPath(name).parts or '\\' in name:
                raise ValueError('Unsafe ZIP member path')
            relative=name[len(prefix):]
            if relative!='SUBMISSION-FILES.json' and not allowed(relative):
                raise ValueError('Forbidden ZIP member')
        manifest=json.loads(archive.read(prefix+'SUBMISSION-FILES.json'))
        actual={row['path'] for row in manifest['files']}
        if set(names)!={prefix+name for name in actual}|{prefix+'SUBMISSION-FILES.json'}:
            raise ValueError('ZIP member list does not match manifest')
        if expected is not None and actual!=set(expected):
            raise ValueError('ZIP does not match reviewed source allowlist')
        for row in manifest['files']:
            data=archive.read(prefix+row['path'])
            if len(data)!=row['bytes'] or hashlib.sha256(data).hexdigest()!=row['sha256']:
                raise ValueError('ZIP source checksum mismatch')
            if scan_text(row['path'],data):
                raise ValueError('ZIP contains a credential requiring review')
    return {'source_files':len(actual),'zip_members':len(names),'bytes':destination.stat().st_size,
            'sha256':hashlib.sha256(destination.read_bytes()).hexdigest()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',type=Path)
    args=parser.parse_args()
    if args.verify:
        print(json.dumps(verify_archive(args.verify),indent=2));return 0
    tracked=subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode('utf-8').rstrip('\0').split('\0')
    selected,excluded,findings=select_files(ROOT,set(tracked)|ADDITIONS)
    # Sensitive tracked paths are an audit failure even though excluded from ZIP.
    for name in excluded:
        if name in tracked:
            findings.append({'file':name,'category':'tracked-file-outside-submission-allowlist'})
    audit=ROOT/'artifacts/final-submission/security-audit.json'
    audit.parent.mkdir(parents=True,exist_ok=True)
    audit.write_text(json.dumps({'tracked_count':len(tracked),'selected_count':len(selected),
        'excluded':excluded,'findings':findings},ensure_ascii=False,indent=2),encoding='utf-8')
    if findings:
        print('Packaging blocked. Review file paths/categories in security-audit.json; no secret values printed.')
        return 1
    metadata={'baseline_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'branch':subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip(),
        'created_utc':datetime.now(timezone.utc).isoformat(),
        'source_state':'Reviewed working tree including explicit uncommitted Prompt 11 deliverables.'}
    destination=ROOT/'dist'/ZIP_NAME
    result=build_archive(ROOT,destination,selected,metadata)
    destination.with_suffix('.zip.sha256').write_text(result['sha256']+'  '+ZIP_NAME+'\n',encoding='ascii')
    (ROOT/'artifacts/final-submission/package-result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(json.dumps(result,indent=2));return 0


if __name__=='__main__':
    raise SystemExit(main())
