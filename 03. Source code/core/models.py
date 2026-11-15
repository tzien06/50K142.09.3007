from django.conf import settings
from django.db import models


class IdentifierSequence(models.Model):
    namespace = models.CharField(max_length=40, primary_key=True)
    value = models.PositiveBigIntegerField(default=0)


class AuditLog(models.Model):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    action = models.CharField(
        max_length=40,
        choices=[
            (x, x)
            for x in [
                "logout",
                "inventory_update",
                "order_update",
                "order_delete",
                "product_update",
                "payment_confirm",
            ]
        ],
    )
    target = models.CharField(max_length=100, blank=True)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Draft(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    form_key = models.SlugField(max_length=80)
    payload = models.JSONField(default=dict)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "form_key"], name="one_draft_per_user_form"
            )
        ]
