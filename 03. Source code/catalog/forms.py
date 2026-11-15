import re
import unicodedata
from decimal import Decimal
from django import forms
from .models import Product

from .constants import PRICE_FIELDS, EDIT_FIELDS, ADD_FIELDS


class UnitInput(forms.TextInput):
    def format_value(self, value):
        text = super().format_value(value)
        return 'Kg' if isinstance(text, str) and text.lower() == 'kg' else text


class MoneyInput(forms.TextInput):
    def format_value(self, value):
        text = super().format_value(value)
        if text is None or not re.fullmatch(r'(?:[0-9]+|[1-9][0-9]{0,2}(?:\.[0-9]{3})+)', str(text)):
            return text
        digits = str(text).replace('.', '').lstrip('0') or '0'
        return re.sub(r'\B(?=(\d{3})+(?!\d))', '.', digits)


class MoneyField(forms.CharField):
    def clean(self, value):
        value = super().clean(value)
        if not re.fullmatch(r"(?:[0-9]+|[1-9][0-9]{0,2}(?:\.[0-9]{3})+)", value):
            raise forms.ValidationError("Giá trị phải là số lớn hơn 0")
        amount = Decimal(value.replace(".", ""))
        if amount <= 0:
            raise forms.ValidationError("Giá trị phải là số lớn hơn 0")
        if amount > 999999999:
            raise forms.ValidationError("Giá trị tối đa là 999.999.999")
        return amount


class ProductForm(forms.Form):
    name = forms.CharField(label="Tên sản phẩm", max_length=100)
    unit = forms.CharField(label="Đơn vị tính", max_length=10)
    wholesale_threshold = forms.IntegerField(
        label="Số lượng đạt mức sỉ", min_value=2, max_value=2147483647
    )
    cost_price = MoneyField(label="Giá nhập")
    retail_price = MoneyField(label="Giá bán lẻ")
    wholesale_price = MoneyField(label="Giá bán sỉ")
    loyal_retail_price = MoneyField(label="Giá lẻ KH thân thiết")
    loyal_wholesale_price = MoneyField(label="Giá sỉ KH thân thiết")

    def __init__(self, *args, product=None, **kwargs):
        self.product = product
        self.editing = product is not None
        super().__init__(*args, **kwargs)
        if self.editing:
            del self.fields["wholesale_threshold"]
        self.initial['unit'] = product.unit if self.editing else 'kg'
        if self.initial['unit'].lower() == 'kg':
            self.initial['unit'] = 'kg'
        for name, field in self.fields.items():
            field.error_messages["required"] = "Không được để trống"
            if name == "wholesale_threshold":
                for error in ("invalid", "min_value"):
                    field.error_messages[error] = "Số lượng đạt mức sỉ phải lớn hơn 1"
            widget = MoneyInput if name in PRICE_FIELDS else UnitInput if name == 'unit' else forms.TextInput
            field.widget = widget(
                attrs={
                    "id": f"id_{name}",
                    "data-product-field": "",
                    "data-draft-field": "",
                    "required": True,
                    "maxlength": (
                        100 if name == "name" else 10 if name == "unit" else 40
                    ),
                }
            )
            if name in PRICE_FIELDS or name == "wholesale_threshold":
                field.widget.attrs["inputmode"] = "numeric"
            if name in PRICE_FIELDS:
                field.widget.attrs['data-money'] = ''
        placeholders = {
            "name": "Cá chỉ vàng",
            "unit": "Đơn vị tính",
            "wholesale_threshold": "10",
            "cost_price": "230.000",
            "retail_price": "280.000",
            "wholesale_price": "260.000",
            "loyal_retail_price": "270.000",
            "loyal_wholesale_price": "250.000",
        }
        for name, field in self.fields.items():
            field.widget.attrs["placeholder"] = placeholders[name]

    def clean_name(self):
        name = unicodedata.normalize("NFC", self.cleaned_data["name"])
        existing = Product.objects.filter(name_key=name.casefold())
        if self.product:
            existing = existing.exclude(pk=self.product.pk)
        if existing.exists():
            raise forms.ValidationError("Tên sản phẩm đã tồn tại")
        return name

    def clean_unit(self):
        unit = self.cleaned_data["unit"]
        return "kg" if unit.lower() == "kg" else unit

    def has_business_changes(self):
        return not self.editing or any(
            self.cleaned_data.get(key) != getattr(self.product, key)
            for key in EDIT_FIELDS
        )
