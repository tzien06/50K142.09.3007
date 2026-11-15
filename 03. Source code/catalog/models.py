from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.db.models.functions import Lower
from django.core.exceptions import ValidationError
import unicodedata
from core.validators import product_code_validator
from core.codes import price_history_code


def price_field():
    return models.DecimalField(
        max_digits=9, decimal_places=0, validators=[MinValueValidator(1)]
    )


class Product(models.Model):
    code = models.CharField(
        max_length=5, primary_key=True, validators=[product_code_validator]
    )
    name = models.CharField(max_length=100, unique=True)
    name_key = models.CharField(max_length=100, unique=True, editable=False, blank=True)
    unit = models.CharField(max_length=10, default="kg")
    cost_price = price_field()
    retail_price = price_field()
    wholesale_price = price_field()
    loyal_retail_price = price_field()
    loyal_wholesale_price = price_field()
    wholesale_threshold = models.PositiveIntegerField(validators=[MinValueValidator(2)])
    status = models.CharField(
        max_length=50,
        default="Đang kinh doanh",
        choices=[
            ("Đang kinh doanh", "Đang kinh doanh"),
            ("Ngừng kinh doanh", "Ngừng kinh doanh"),
        ],
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                Lower("name"), name="product_name_case_insensitive"
            ),
            models.CheckConstraint(
                condition=models.Q(
                    code__regex=r"^(?:[A-Z][0-9]{4}|[A-Z]{2}[0-9]{3}|[A-Z]{3}[0-9]{2})$"
                ),
                name="product_code_format",
            ),
            models.CheckConstraint(
                condition=models.Q(wholesale_threshold__gt=1),
                name="wholesale_threshold_gt_1",
            ),
        ] + [
            models.CheckConstraint(
                condition=models.Q(**{f"{field}__gt": 0}), name=f"{field}_positive"
            )
            for field in [
                "cost_price",
                "retail_price",
                "wholesale_price",
                "loyal_retail_price",
                "loyal_wholesale_price",
            ]
        ]

    def clean(self):
        self.name_key = unicodedata.normalize("NFC", self.name).casefold()
        if Product.objects.filter(name_key=self.name_key).exclude(pk=self.pk).exists():
            raise ValidationError({"name": "Tên sản phẩm đã tồn tại"})

    def save(self, *args, **kwargs):
        self.name_key = unicodedata.normalize("NFC", self.name).casefold()
        if kwargs.get("update_fields") and "name" in kwargs["update_fields"]:
            kwargs["update_fields"] = set(kwargs["update_fields"]) | {"name_key"}
        return super().save(*args, **kwargs)

    def delete(self, using=None, keep_parents=False):
        from django.utils import timezone

        self.status = "Ngừng kinh doanh"
        self.deleted_at = timezone.now()
        self.save(update_fields=["status", "deleted_at"])

    @classmethod
    def allocate_code(cls, prefix):
        from core.codes import next_code

        if not prefix.isascii() or not prefix.isalpha() or not 1 <= len(prefix) <= 3:
            raise ValueError("Tiền tố phải có 1–3 chữ cái ASCII")
        return next_code(
            "product-" + prefix.upper(), prefix.upper(), 5 - len(prefix), cls
        )


class PriceHistory(models.Model):
    code = models.CharField(max_length=6, primary_key=True, editable=False)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    change = models.CharField(max_length=200)
    old_value = models.TextField()
    new_value = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.code:
            self.code = price_history_code()
        return super().save(*args, **kwargs)
