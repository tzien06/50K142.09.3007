from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from core.codes import order_item_code


class Order(models.Model):
    submission_key = models.UUIDField(unique=True, null=True, blank=True, editable=False)
    version = models.PositiveIntegerField(default=0)
    code = models.CharField(
        max_length=7, primary_key=True, validators=[RegexValidator(r"^DH[0-9]{5}$")]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=20,
        default="Đang xử lý",
        choices=[(x, x) for x in ["Đang xử lý", "Đã hoàn tất", "Đã xóa"]],
    )
    total = models.DecimalField(
        max_digits=9, decimal_places=0, validators=[MinValueValidator(0)]
    )
    customer = models.ForeignKey("customers.Customer", on_delete=models.PROTECT)
    customer_group = models.ForeignKey(
        "customers.CustomerGroup", on_delete=models.PROTECT
    )
    customer_group_name = models.CharField(max_length=100)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_orders",
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="updated_orders",
        null=True,
        blank=True,
    )
    deleted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="deleted_orders",
        null=True,
        blank=True,
    )
    paid_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="paid_orders",
        null=True,
        blank=True,
    )
    updated_at = models.DateTimeField(null=True, blank=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    paid_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(total__gte=0), name="order_total_nonnegative"
            ),
            models.CheckConstraint(
                condition=models.Q(code__regex=r"^DH[0-9]{5}$"),
                name="order_code_format",
            ),
        ]

    def delete(self, using=None, keep_parents=False):
        raise NotImplementedError(
            "Xóa đơn phải qua dịch vụ giao dịch hoàn tồn ở UC_06."
        )

    @classmethod
    def allocate_code(cls):
        from core.codes import next_code

        return next_code("order", "DH", 5, cls)


class OrderItem(models.Model):
    code = models.CharField(max_length=10, primary_key=True, editable=False)
    order = models.ForeignKey(Order, on_delete=models.PROTECT, related_name="items")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT)
    quantity = models.DecimalField(
        max_digits=9, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    unit = models.CharField(max_length=10, default="kg")
    sale_price = models.DecimalField(
        max_digits=9, decimal_places=0, validators=[MinValueValidator(0)]
    )
    cost_price_at_sale = models.DecimalField(
        max_digits=9, decimal_places=0, validators=[MinValueValidator(0)]
    )
    subtotal = models.DecimalField(
        max_digits=9, decimal_places=0, validators=[MinValueValidator(0)]
    )

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = order_item_code()
        return super().save(*args, **kwargs)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0), name="item_quantity_positive"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    sale_price__gte=0, cost_price_at_sale__gte=0, subtotal__gte=0
                ),
                name="item_prices_nonnegative",
            ),
        ]
