from decimal import Decimal, InvalidOperation
from django import template
register = template.Library()

@register.filter
def money(value):
    try:
        return f'{Decimal(value):,.0f}'.replace(',', '.')
    except (InvalidOperation, TypeError):
        return '0'

@register.filter
def kg(value):
    try:
        return format(Decimal(value).normalize(), 'f')
    except (InvalidOperation, TypeError):
        return ''
