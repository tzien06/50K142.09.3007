from accounts.models import Role

# key, label, SVG icon, roles allowed
FEATURES = [
    ("products", "Quản lý sản phẩm", "box", [Role.OWNER, Role.SALES]),
    ("accounts", "Quản lý tài khoản và phân quyền", "users", [Role.OWNER]),
    ("reports", "Báo cáo doanh thu / lợi nhuận", "chart", [Role.OWNER]),
    ("customers", "Quản lý khách hàng", "contact", [Role.OWNER, Role.SALES]),
    ("stock", "Xem số lượng tồn kho", "layers", [Role.OWNER, Role.SALES]),
    ("orders", "Quản lý đơn hàng", "clipboard", [Role.OWNER, Role.SALES]),
    ("inventory", "Quản lý tồn kho", "warehouse", [Role.OWNER, Role.WAREHOUSE]),
    ("customer-add", "Thêm khách hàng", "user-plus", [Role.OWNER, Role.SALES]),
    ("customer-search", "Tra cứu khách hàng", "user-search", [Role.OWNER, Role.SALES]),
    (
        "customer-edit",
        "Sửa thông tin khách hàng",
        "user-edit",
        [Role.OWNER, Role.SALES],
    ),
]


def home_features(role):
    keys = {
        "CH": [
            "products",
            "accounts",
            "reports",
            "customers",
            "stock",
            "orders",
            "inventory",
        ],
        "BH": ["stock", "orders", "customer-add", "customer-search", "customer-edit", "products"],
        "KHO": ["inventory"],
    }.get(role, [])
    by_key = {f[0]: {"key": f[0], "label": f[1], "icon": f[2]} for f in FEATURES}
    return [by_key[key] for key in keys]


def menu_features(role):
    return home_features(role)
