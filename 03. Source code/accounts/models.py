from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models
from core.validators import phone_validator


class Role(models.Model):
    OWNER, SALES, WAREHOUSE = "CH", "BH", "KHO"
    code = models.CharField(max_length=4, primary_key=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, phone, password=None, **extra_fields):
        phone_validator(phone)
        user = self.model(phone=phone, **extra_fields)
        user.set_password(password)
        user.save(using=self._db, force_insert=True)
        return user

    def create_superuser(self, phone, password, **extra_fields):
        role, _ = Role.objects.get_or_create(
            code=Role.OWNER, defaults={"name": "Chủ cửa hàng"}
        )
        extra_fields.update(is_staff=True, is_superuser=True, role=role)
        return self.create_user(phone, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    phone = models.CharField(
        max_length=10, primary_key=True, validators=[phone_validator]
    )
    full_name = models.CharField(max_length=100)
    role = models.ForeignKey(Role, on_delete=models.PROTECT)
    is_active = models.BooleanField(default=True, db_column="isActive")
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    deleted_at = models.DateTimeField(null=True, blank=True)
    deleted_by = models.ForeignKey(
        "self", on_delete=models.PROTECT, null=True, blank=True
    )
    objects = UserManager()
    USERNAME_FIELD = "phone"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(phone__regex=r"^[0-9]{10}$"),
                name="user_phone_10_digits",
            )
        ]

    def delete(self, using=None, keep_parents=False):
        from django.utils import timezone

        self.is_active = False
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_active", "deleted_at", "deleted_by"])

    def __str__(self):
        return self.full_name
