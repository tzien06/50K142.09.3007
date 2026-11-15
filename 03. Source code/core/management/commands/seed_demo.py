from decimal import Decimal
from django.core.management.base import BaseCommand
from django.db import transaction
from accounts.models import User
from catalog.models import Product
from customers.models import Customer
from inventory.models import Stock
from .bootstrap_prod import bootstrap_reference_data


class Command(BaseCommand):
    help = "Tạo dữ liệu mẫu; chạy lại không trùng, không đặt lại mật khẩu đã tồn tại."

    def add_arguments(self, parser):
        parser.add_argument('--with-orders', action='store_true', help='Tạo thêm 4 đơn mẫu qua dịch vụ trừ tồn; không tạo trùng.')

    @transaction.atomic
    def handle(self, *args, **options):
        bootstrap_reference_data()
        for phone, name, role in [
            ("0900000001", "Chủ cửa hàng", "CH"),
            ("0900000002", "Nhân viên bán hàng", "BH"),
            ("0900000003", "Nhân viên kho", "KHO"),
        ]:
            if not User.objects.filter(pk=phone).exists():
                User.objects.create_user(
                    phone, "Demo@12345", full_name=name, role_id=role
                )
        names = [
            ("CA001", "Cá Đét nguyên đầu"),
            ("CA002", "Cá Đét bấm đầu"),
            ("MUC01", "Mực khô 4-10 con"),
            ("MUC02", "Mực khô 11-15 con"),
            ("MUC03", "Mực khô 18-20 con"),
            ("MUC04", "Mực khô 25-30 con"),
            ("MUC05", "Mực khô 35-40 con"),
            ("MUC06", "Mực khô 41-50 con"),
            ("TOM01", "Tôm khô loại 1"),
            ("CA003", "Cá chỉ vàng"),
        ]
        for i, (code, name) in enumerate(names):
            base = Decimal(180000 + i * 20000)
            product, _ = Product.objects.get_or_create(
                code=code,
                defaults={
                    "name": name,
                    "cost_price": base - 50000,
                    "retail_price": base,
                    "wholesale_price": base - 10000,
                    "loyal_retail_price": base - 5000,
                    "loyal_wholesale_price": base - 15000,
                    "wholesale_threshold": 10,
                },
            )
            Stock.objects.get_or_create(
                product=product,
                defaults={
                    "code": code,
                    "quantity": [50, 40, 60, 32, 18, 0, 15, 9, 30, 25][i],
                    "minimum": 20,
                    "last_received": 100,
                },
            )
        for i, name in enumerate(
            [
                "Nguyễn Thị Lan",
                "Trần Văn Nam",
                "Lê Thị Hoa",
                "Phạm Văn Bình",
                "Hoàng Thị Mai",
                "Đặng Văn An",
            ],
            start=1,
        ):
            Customer.objects.get_or_create(
                code=f"KH{i:08}",
                defaults={
                    "name": name,
                    "phone": f"091000{i:04}",
                    "address": "Đà Nẵng",
                    "group_id": ["LE", "LETT", "SI", "SITT"][(i - 1) % 4],
                },
            )
        if options.get('with_orders'):
            from uuid import uuid5, NAMESPACE_URL
            from orders import services
            from orders.models import Order
            actor = User.objects.get(pk='0900000002')
            for number, code in enumerate(['MUC01', 'MUC02', 'MUC03', 'CA001'], 1):
                key = uuid5(NAMESPACE_URL, f'nt-dried-seafood-demo-order-{number}')
                if Order.objects.filter(submission_key=key).exists():
                    continue
                order = services.create_order(actor=actor, customer_code=f'KH{number:08}', cart={code: '1'}, submission_key=key)
                if number % 2 == 0:
                    services.pay_order(actor=actor, code=order.pk)
        self.stdout.write(
            self.style.SUCCESS(
                "Đã tạo dữ liệu demo. Tài khoản và mật khẩu xem README.md."
            )
        )
