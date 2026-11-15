import unicodedata
from django.db import migrations, models


def populate_name_keys(apps, schema_editor):
    Customer = apps.get_model('customers', 'Customer')
    for customer in Customer.objects.all().iterator():
        Customer.objects.filter(pk=customer.pk).update(name_key=unicodedata.normalize('NFC', customer.name).casefold())


class Migration(migrations.Migration):
    dependencies = [('customers', '0001_initial')]
    operations = [
        migrations.AddField(model_name='customer', name='name_key', field=models.CharField(max_length=100, db_index=True, editable=False, blank=True, default=''), preserve_default=False),
        migrations.RunPython(populate_name_keys, migrations.RunPython.noop),
    ]
