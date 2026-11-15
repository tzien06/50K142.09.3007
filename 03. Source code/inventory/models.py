from decimal import Decimal
from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from core.codes import stock_history_code


class Stock(models.Model):
    code = models.CharField(max_length=5, primary_key=True)
    product = models.OneToOneField(
        "catalog.Product", on_delete=models.PROTECT, related_name="stock"
    )
    quantity = models.DecimalField(
        max_digits=9, decimal_places=2, default=0, validators=[MinValueValidator(0)]
    )
    minimum = models.DecimalField(
        max_digits=9, decimal_places=2, default=0, validators=[MinValueValidator(0)]
    )
    last_received = models.DecimalField(
        max_digits=9, decimal_places=2, default=0, validators=[MinValueValidator(0)]
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(**{f"{field}__gte": 0}),
                name=f"stock_{field}_nonnegative",
            )
            for field in ["quantity", "minimum", "last_received"]
        ]

    @property
    def status(self):
        return (
            "Hết hàng"
            if self.quantity == 0
            else ("Sắp hết" if self.quantity <= self.minimum else "Còn đủ")
        )


class StockHistory(models.Model):
    code = models.CharField(max_length=6, primary_key=True, editable=False)
    stock = models.ForeignKey(Stock, on_delete=models.PROTECT)
    quantity = models.DecimalField(
        max_digits=9, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))]
    )
    before = models.DecimalField(
        max_digits=9, decimal_places=2, validators=[MinValueValidator(0)]
    )
    after = models.DecimalField(
        max_digits=9, decimal_places=2, validators=[MinValueValidator(0)]
    )
    kind = models.CharField(max_length=4, choices=[("Nhập", "Nhập"), ("Xuất", "Xuất")])
    note = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = stock_history_code()
        return super().save(*args, **kwargs)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(quantity__gt=0), name="stock_history_positive"
            ),
            models.CheckConstraint(
                condition=models.Q(before__gte=0, after__gte=0),
                name="stock_history_nonnegative",
            ),
        ]
