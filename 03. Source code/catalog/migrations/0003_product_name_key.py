import unicodedata
from django.db import migrations, models


def normalize_names(apps, schema_editor):
    Product = apps.get_model('catalog', 'Product')
    for product in Product.objects.all():
        product.name_key = unicodedata.normalize('NFC', product.name).casefold()
        product.save(update_fields=['name_key'])


class Migration(migrations.Migration):
    dependencies = [('catalog', '0002_remove_pricehistory_id_pricehistory_code')]
    operations = [
        migrations.AddField(model_name='product', name='name_key', field=models.CharField(max_length=100, unique=True, editable=False, blank=True, null=True)),
        migrations.RunPython(normalize_names, migrations.RunPython.noop),
        migrations.AlterField(model_name='product', name='name_key', field=models.CharField(max_length=100, unique=True, editable=False, blank=True)),
    ]
