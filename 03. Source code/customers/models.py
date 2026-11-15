from django.db import models
from core.validators import phone_validator
import unicodedata


class CustomerGroup(models.Model):
    code = models.CharField(max_length=10, primary_key=True)
    name = models.CharField(max_length=100)


class Customer(models.Model):
    code = models.CharField(max_length=10, primary_key=True)
    name = models.CharField(max_length=50)
    name_key = models.CharField(
        max_length=100, db_index=True, editable=False, blank=True
    )
    phone = models.CharField(max_length=10, unique=True, validators=[phone_validator])
    address = models.CharField(max_length=100, blank=True, default="")
    group = models.ForeignKey(CustomerGroup, on_delete=models.PROTECT, default="LE")
    note = models.CharField(max_length=100, blank=True, null=True)

    def save(self, *args, **kwargs):
        self.name_key = unicodedata.normalize("NFC", self.name).casefold()
        if kwargs.get("update_fields") and "name" in kwargs["update_fields"]:
            kwargs["update_fields"] = set(kwargs["update_fields"]) | {"name_key"}
        return super().save(*args, **kwargs)

    class Meta:
        ordering = ["name", "code"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(phone__regex=r"^[0-9]{10}$"),
                name="customer_phone_10_digits",
            )
        ]
