import unicodedata
from django.core import signing
from .models import Product

CODE_SALT = 'catalog.product-code'


def prefix_for_name(name):
    first_word = name.strip().split()[0] if name.strip() else ''
    normalized = unicodedata.normalize('NFD', first_word.replace('đ', 'd').replace('Đ', 'D'))
    letters = ''.join(char for char in normalized if char.isascii() and char.isalpha()).upper()
    return letters[:3] if len(letters) >= 2 else 'SP'


def reserve_code(name, user, token=''):
    reservation = signing.loads(token, salt=CODE_SALT) if token else None
    if reservation and reservation.get('user') != user.pk:
        raise signing.BadSignature
    if reservation and (not name.strip() or reservation['code'].rstrip('0123456789') == prefix_for_name(name)):
        return reservation['code'], token
    if not name.strip():
        return '', ''
    code = Product.allocate_code(prefix_for_name(name))
    return code, signing.dumps({'code': code, 'user': user.pk}, salt=CODE_SALT)
