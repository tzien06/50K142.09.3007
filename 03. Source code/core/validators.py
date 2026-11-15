from django.core.validators import RegexValidator

phone_validator = RegexValidator(r"^[0-9]{10}$", "Số điện thoại phải đủ 10 chữ số")
product_code_validator = RegexValidator(
    r"^[A-Z]{1,3}[0-9]{2,4}$", "Mã sản phẩm phải có 5 ký tự dạng CA001 hoặc MUC01"
)
