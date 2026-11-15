from django import forms
from django.contrib.auth import authenticate

INVALID_LOGIN = "Tên đăng nhập hoặc mật khẩu không đúng"


class LoginForm(forms.Form):
    phone = forms.CharField(
        max_length=100, error_messages={"required": "Không được để trống"}
    )
    password = forms.CharField(
        strip=False,
        error_messages={"required": "Không được để trống"},
        widget=forms.PasswordInput,
    )

    def __init__(self, request=None, *args, **kwargs):
        self.request = request
        self.user = None
        super().__init__(*args, **kwargs)

    def clean(self):
        data = super().clean()
        if data.get("phone") and data.get("password"):
            self.user = authenticate(
                self.request, phone=data["phone"], password=data["password"]
            )
            if self.user is None:
                raise forms.ValidationError(INVALID_LOGIN)
        return data


class EmployeeForm(forms.Form):
    phone = forms.RegexField(
        regex=r"^[0-9]{10}$",
        max_length=10,
        label="Tên đăng nhập",
        error_messages={"invalid": "Số điện thoại phải đủ 10 chữ số"},
    )
    password = forms.CharField(
        label="Mật khẩu", strip=False, widget=forms.PasswordInput
    )
    full_name = forms.CharField(label="Tên nhân viên", max_length=100)
    role = forms.ChoiceField(
        label="Vai trò",
        choices=[("BH", "Nhân viên bán hàng"), ("KHO", "Nhân viên kho")],
        widget=forms.RadioSelect,
        error_messages={"invalid_choice": "Vui lòng chọn vai trò nhân viên hợp lệ"},
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.error_messages["required"] = "Không được để trống"
        self.fields["phone"].widget = forms.TextInput(
            attrs={
                "placeholder": "Nhập số điện thoại",
                "inputmode": "numeric",
                "maxlength": 10,
                "autocomplete": "off",
                "data-draft-field": "",
            }
        )
        self.fields["password"].widget.attrs.update(
            placeholder="Nhập mật khẩu", autocomplete="new-password"
        )
        self.fields["full_name"].widget.attrs.update(
            placeholder="Nhập tên nhân viên",
            autocomplete="off",
            **{"data-draft-field": ""}
        )

    def clean_phone(self):
        from .models import User

        phone = self.cleaned_data["phone"]
        if User.objects.filter(pk=phone).exists():
            raise forms.ValidationError("Tên đăng nhập đã tồn tại")
        return phone
