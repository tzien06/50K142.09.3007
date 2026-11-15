"""Capture source metadata for submission docs without querying application data."""
import ast
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
os.environ['DEBUG'] = 'True'
import django
django.setup()
from django.apps import apps
from django.db.models import NOT_PROVIDED

DOMAIN = ['accounts','catalog','customers','inventory','orders','reports','core']
output = ROOT / 'artifacts/integration-10d'
output.mkdir(parents=True, exist_ok=True)
inventory = {'models':[], 'migrations':{}, 'templates':[], 'css':[], 'js':[], 'tests':{}}
sections = []
for app in DOMAIN:
    inventory['migrations'][app] = [path.name for path in sorted((ROOT / app / 'migrations').glob('[0-9]*.py'))]
    for model in apps.get_app_config(app).get_models():
        info = {'model':model._meta.label, 'table':model._meta.db_table, 'fields':[],
                'constraints':[constraint.name for constraint in model._meta.constraints]}
        lines = [f'### {model._meta.label} — `{model._meta.db_table}`', '',
                 '| Trường / cột | Kiểu | Ràng buộc và ý nghĩa kỹ thuật |', '|---|---|---|']
        for field in model._meta.concrete_fields:
            details = []
            if field.primary_key: details.append('PK')
            elif field.unique: details.append('UNIQUE')
            details.append('NULL' if field.null else 'NOT NULL')
            if field.max_length: details.append('max_length=' + str(field.max_length))
            if getattr(field, 'max_digits', None):
                details.append(f'Decimal({field.max_digits},{field.decimal_places})')
            if field.is_relation:
                details.append('FK → ' + field.remote_field.model._meta.label + '; ' + field.remote_field.on_delete.__name__)
            if field.default is not NOT_PROVIDED:
                details.append('default=' + (field.default.__name__ + '()' if callable(field.default) else repr(field.default)))
            if getattr(field,'auto_now',False): details.append('auto_now')
            if getattr(field,'auto_now_add',False): details.append('auto_now_add')
            if field.choices: details.append('choices=' + repr(list(field.choices)))
            info['fields'].append({'name':field.name,'column':field.column,'type':field.get_internal_type(),'details':details})
            lines.append(f'| `{field.name}` / `{field.column}` | {field.get_internal_type()} | ' + '; '.join(details).replace('|','\\|') + ' |')
        if info['constraints']:
            lines += ['', 'Constraints: ' + ', '.join('`'+name+'`' for name in info['constraints']) + '.']
        if model._meta.many_to_many:
            lines += ['', 'Quan hệ M2M Django: ' + ', '.join('`'+field.name+'`' for field in model._meta.many_to_many) + '.']
        inventory['models'].append(info)
        sections.append('\n'.join(lines))
    for file in sorted((ROOT / app).glob('*test*.py')):
        tree = ast.parse(file.read_text(encoding='utf-8'))
        inventory['tests'][str(file.relative_to(ROOT)).replace('\\','/')] = [node.name for node in ast.walk(tree)
            if isinstance(node, ast.FunctionDef) and node.name.startswith('test_')]
for key, directory, extension in [('templates','templates','html'),('css','static/css','css'),('js','static/js','js')]:
    inventory[key] = [str(path.relative_to(ROOT)).replace('\\','/') for path in sorted((ROOT / directory).rglob('*.'+extension))]
(output / 'source-inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
(output / 'data-dictionary.md').write_text('\n\n'.join(sections)+'\n',encoding='utf-8')
print('Models:',len(inventory['models']), 'Templates:',len(inventory['templates']),
      'CSS:',len(inventory['css']), 'JS:',len(inventory['js']), 'Tests:',sum(map(len,inventory['tests'].values())))
