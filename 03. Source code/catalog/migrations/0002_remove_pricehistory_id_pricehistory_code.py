from django.db import migrations, models


def pad_codes(apps, schema_editor):
    Model = apps.get_model('catalog', 'pricehistory')
    for row in Model.objects.all():
        old = row.pk
        new = '' + str(old).zfill(6)
        Model.objects.filter(pk=old).update(code=new)


class Migration(migrations.Migration):
    dependencies = [('catalog', '0001_initial'), ('core', '0002_identifiersequence')]
    operations = [
        migrations.RenameField(model_name='pricehistory', old_name='id', new_name='code'),
        migrations.AlterField(model_name='pricehistory', name='code', field=models.CharField(max_length=6, primary_key=True, editable=False, serialize=False)),
        migrations.RunPython(pad_codes, migrations.RunPython.noop),
    ]
