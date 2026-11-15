from django.db import migrations, models


def pad_codes(apps, schema_editor):
    Model = apps.get_model('orders', 'orderitem')
    for row in Model.objects.all():
        old = row.pk
        new = 'CT' + str(old).zfill(8)
        Model.objects.filter(pk=old).update(code=new)


class Migration(migrations.Migration):
    dependencies = [('orders', '0001_initial'), ('core', '0002_identifiersequence')]
    operations = [
        migrations.RenameField(model_name='orderitem', old_name='id', new_name='code'),
        migrations.AlterField(model_name='orderitem', name='code', field=models.CharField(max_length=10, primary_key=True, editable=False, serialize=False)),
        migrations.RunPython(pad_codes, migrations.RunPython.noop),
    ]
