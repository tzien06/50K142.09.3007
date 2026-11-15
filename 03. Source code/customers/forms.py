from django import forms
from .models import Customer

from .constants import GROUPS

PHONE_ADD_ERROR = "Số điện thoại phải đủ 10 chữ số và chưa từng tồn tại trên hệ thống"


class CustomerForm(forms.Form):
    name = forms.CharField(
        label="Tên khách hàng",
        max_length=50,
        widget=forms.TextInput(
            attrs={"placeholder": "Nhập tên khách hàng", "data-draft-field": ""}
        ),
    )
    phone = forms.RegexField(
        label="Số điện thoại",
        regex=r"^[0-9]{10}$",
        max_length=10,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Nhập số điện thoại",
                "inputmode": "numeric",
                "maxlength": 10,
            }
        ),
    )
    address = forms.CharField(
        label="Địa chỉ",
        max_length=100,
        required=False,
        widget=forms.TextInput(
            attrs={"placeholder": "Nhập địa chỉ", "data-draft-field": ""}
        ),
    )
    note = forms.CharField(
        label="Ghi chú",
        max_length=100,
        required=False,
        widget=forms.Textarea(
            attrs={"placeholder": "Nhập ghi chú (nếu cần)", "data-draft-field": ""}
        ),
    )

    def __init__(self, *args, code=None, owner=False, **kwargs):
        self.code, self.owner = code, owner
        super().__init__(*args, **kwargs)
        if code and not owner:
            del self.fields["phone"]
        for field in self.fields.values():
            field.error_messages["required"] = "Không được để trống"
        if "phone" in self.fields:
            self.fields["phone"].error_messages.update(
                invalid="Số điện thoại phải đủ 10 chữ số" if code else PHONE_ADD_ERROR,
                max_length=(
                    "Số điện thoại phải đủ 10 chữ số" if code else PHONE_ADD_ERROR
                ),
            )
            if code and owner:
                self.fields["phone"].widget.attrs["data-draft-field"] = ""

    def clean_phone(self):
        phone = self.cleaned_data["phone"]
        existing = Customer.objects.filter(phone=phone)
        if self.code:
            existing = existing.exclude(pk=self.code)
        if existing.exists():
            raise forms.ValidationError(
                "Số điện thoại này đã tồn tại" if self.code else PHONE_ADD_ERROR
            )
        return phone

    def redact_phone(self):
        if not self.owner and "phone" in self.fields:
            data = self.data.copy()
            data["phone"] = ""
            self.data = data
            if hasattr(self, "cleaned_data"):
                self.cleaned_data.pop("phone", None)


class GroupForm(forms.Form):
    group = forms.ChoiceField(
        choices=GROUPS,
        error_messages={
            "required": "Vui lòng chọn phân loại mới",
            "invalid_choice": "Phân loại không hợp lệ",
        },
    )
