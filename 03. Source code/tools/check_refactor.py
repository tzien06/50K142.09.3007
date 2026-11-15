"""Run structural-refactor gates with UTF-8 logs and real subprocess exit codes."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path(os.environ.get('QA_OUTPUT_DIR', str(ROOT / 'artifacts/refactor-10c/final')))


def main():
    OUTPUT.mkdir(parents=True, exist_ok=True)
    environment = os.environ.copy()
    environment.update(DEBUG='True', PYTHONIOENCODING='utf-8')
    commands = [
        ('check', [sys.executable, 'manage.py', 'check']),
        ('tests', [sys.executable, 'manage.py', 'test', '--noinput']),
        ('migrations', [sys.executable, 'manage.py', 'makemigrations', '--check', '--dry-run']),
        ('diff', ['git', 'diff', '--check']),
        ('frontend-contracts', ['node', 'tools/test_frontend_modules.mjs']),
    ]
    commands.extend(('syntax-' + path.stem, ['node', '--check', str(path.relative_to(ROOT))])
                    for path in sorted((ROOT / 'static/js').glob('*.js')))
    results = []
    for name, command in commands:
        with (OUTPUT / (name + '.log')).open('w', encoding='utf-8') as log:
            result = subprocess.run(command, cwd=ROOT, env=environment, stdout=log, stderr=subprocess.STDOUT)
        results.append({'name':name, 'command':command[1:] if command[0] == sys.executable else command,
                        'exit':result.returncode})
        print(name + ': exit ' + str(result.returncode), flush=True)
        (OUTPUT / 'results.json').write_text(json.dumps(results, indent=2), encoding='utf-8')
    errors = []
    for file in sorted([*(ROOT / 'docs/architecture').glob('*.md'), *(ROOT / 'docs/submission').glob('*.md')]):
        text = file.read_text(encoding='utf-8')
        if len(re.findall(r'^```', text, re.M)) % 2:
            errors.append(str(file.relative_to(ROOT)) + ': unclosed code fence')
        for link in re.findall(r'\[[^\]]*\]\(([^)]+)\)', text):
            if '://' in link or link.startswith('#'):
                continue
            target = link.split('#')[0].strip('<>')
            if target and not (file.parent / target).exists():
                errors.append(str(file.relative_to(ROOT)) + ': missing ' + target)
    (OUTPUT / 'markdown.json').write_text(json.dumps(errors, indent=2), encoding='utf-8')
    print('Markdown: ' + str(len(errors)) + ' errors', flush=True)
    return int(any(result['exit'] for result in results) or bool(errors))


if __name__ == '__main__':
    raise SystemExit(main())
