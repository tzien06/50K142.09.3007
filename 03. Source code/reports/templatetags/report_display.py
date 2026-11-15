from decimal import Decimal, ROUND_HALF_UP
from django import template

register = template.Library()


@register.filter
def millions(value):
    amount = Decimal(value)
    if not amount:
        return '0'
    return format((amount / Decimal(1000000)).quantize(Decimal('.1'), rounding=ROUND_HALF_UP), '.1f').replace('.', ',')
