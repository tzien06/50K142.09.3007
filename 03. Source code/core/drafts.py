"""Role-safe draft schemas shared by reads, writes and the logout notice."""
import json


def allowed_fields(key, role):
    product = {'name', 'unit', 'cost_price', 'retail_price', 'wholesale_price', 'loyal_retail_price', 'loyal_wholesale_price'}
    if key == 'products':
        return product | {'wholesale_threshold'}
    if key.startswith('product-edit-'):
        return product
    if key.startswith('customer-edit-'):
        return {'name', 'address', 'note'} | ({'phone'} if role == 'CH' else set())
    if key.startswith('inventory-update-'):
        return {'quantity', 'note'}
    if key.startswith('order-edit-') or key == 'orders':
        return {'cart', 'customer_code', 'version', 'submission_key', 'units'}
    return {
        'accounts': {'phone', 'full_name', 'role'},
        'customers': {'name', 'address', 'note'},
        'customer-add': {'name', 'address', 'note'},
        'customer-edit': {'name', 'address', 'note'},
        'inventory': {'product_code', 'quantity', 'note'},
    }.get(key, set())


def has_content(key, payload):
    if not isinstance(payload, dict):
        return False
    if key == 'orders' or key.startswith('order-edit-'):
        cart = payload.get('cart', '{}')
        try:
            selected = json.loads(cart) if isinstance(cart, str) else cart
        except (ValueError, TypeError):
            selected = cart
        return bool(selected or payload.get('customer_code'))
    return any(str(value or '').strip() for field, value in payload.items()
               if field not in {'unit', 'product_code', 'version', 'submission_key'})
