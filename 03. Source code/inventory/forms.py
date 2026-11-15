from core.text import search_key  # Backwards-compatible import.
import re
import unicodedata
from decimal import Decimal
from django import forms


def keyword(value):
    value = unicodedata.normalize('NFC', value.strip())
    if len(value) > 100 or (value and not re.fullmatch(r'[\w\s–—.,()/-]+', value, re.UNICODE)):
        raise forms.ValidationError('Từ khóa không hợp lệ')
    return value




class ReceiptForm(forms.Form):
    quantity = forms.DecimalField(max_digits=9, decimal_places=2, min_value=Decimal('0.01'), error_messages={key: 'Số lượng không hợp lệ' for key in ['required', 'invalid', 'min_value', 'max_digits', 'max_decimal_places', 'max_whole_digits']})
    note = forms.CharField(required=False, widget=forms.Textarea)
