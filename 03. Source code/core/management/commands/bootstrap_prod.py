import os
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from accounts.models import Role, User
from customers.models import CustomerGroup


def bootstrap_reference_data():
    for code, name in [
        ("CH", "Chủ cửa hàng"),
        ("BH", "Nhân viên bán hàng"),
        ("KHO", "Nhân viên kho"),
    ]:
        Role.objects.get_or_create(code=code, defaults={"name": name})
    for code, name in [
        ("LE", "Khách lẻ"),
        ("LETT", "Khách lẻ thân thiết"),
        ("SI", "Khách sỉ"),
        ("SITT", "Khách sỉ thân thiết"),
    ]:
        CustomerGroup.objects.get_or_create(code=code, defaults={"name": name})


class Command(BaseCommand):
    help = "Khởi tạo vai trò/nhóm và Chủ từ biến môi trường, không tạo dữ liệu demo."

    @transaction.atomic
    def handle(self, *args, **options):
        bootstrap_reference_data()
        phone = os.environ.get("OWNER_PHONE", os.environ.get("BOOTSTRAP_OWNER_PHONE", ""))
        password = os.environ.get("OWNER_PASSWORD", os.environ.get("BOOTSTRAP_OWNER_PASSWORD", ""))
        if not phone or not password:
            raise CommandError(
                "Cần cả OWNER_PHONE và OWNER_PASSWORD; không có mật khẩu mặc định."
            )
        existing = User.objects.filter(pk=phone).first()
        if existing:
            if existing.role_id != Role.OWNER:
                raise CommandError("OWNER_PHONE đã thuộc tài khoản khác vai trò; không thay đổi tài khoản đó.")
            self.stdout.write(self.style.SUCCESS("Chủ cửa hàng đã tồn tại; giữ nguyên mật khẩu và trạng thái."))
            return
        else:
            try:
                user = User(phone=phone, full_name="Chủ cửa hàng", role_id=Role.OWNER)
                validate_password(password, user=user)
                user.set_password(password)
                user.full_clean()
                user.save(force_insert=True)
            except ValidationError as error:
                raise CommandError("; ".join(error.messages)) from error
        self.stdout.write(self.style.SUCCESS("Đã khởi tạo dữ liệu nền."))
