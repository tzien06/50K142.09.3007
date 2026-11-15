from .models import Stock
from core.text import search_key


def stock_rows():
    # Deliberately project inventory fields only: no product prices in context.
    rows = Stock.objects.filter(product__status='Đang kinh doanh').order_by('product__created_at', 'product_id').values('code', 'product_id', 'product__name', 'product__name_key', 'quantity', 'minimum', 'updated_at')
    result = []
    for row in rows:
        row['name'] = row.pop('product__name')
        row['status'] = 'Hết hàng' if row['quantity'] == 0 else ('Sắp hết' if row['quantity'] <= row['minimum'] else 'Còn đủ')
        row['badge'] = 'empty' if row['quantity'] == 0 else ('low' if row['quantity'] <= row['minimum'] else 'enough')
        result.append(row)
    return result


def filter_rows(rows, query='', status='', product=''):
    """Filter the existing projection without changing Python search semantics."""
    if query:
        rows = [row for row in rows if search_key(query) in search_key(row['product__name_key'])]
    if status:
        rows = [row for row in rows if row['status'] == status]
    if product:
        rows = [row for row in rows if row['product_id'] == product]
    return rows


def overview_data(rows):
    return dict(total=len(rows), empty=sum(row['badge'] == 'empty' for row in rows),
                low=sum(row['badge'] == 'low' for row in rows),
                rows=sorted([row for row in rows if row['badge'] != 'enough'],
                            key=lambda row: (row['quantity'] != 0, row['quantity'], row['product_id'])))
