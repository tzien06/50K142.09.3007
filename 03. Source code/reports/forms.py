import calendar
from datetime import date, timedelta
from django import forms
from django.utils import timezone
from catalog.models import Product
from customers.constants import GROUPS


class ReportFilterForm(forms.Form):
    period = forms.ChoiceField(choices=[('week', 'Tuần'), ('month', 'Tháng'), ('quarter', 'Quý'), ('custom', 'Khoảng ngày')], initial='month')
    start = forms.DateField(required=False, input_formats=['%d/%m/%Y', '%Y-%m-%d'])
    end = forms.DateField(required=False, input_formats=['%d/%m/%Y', '%Y-%m-%d'])
    product = forms.ChoiceField(required=False)
    group = forms.ChoiceField(required=False, choices=[('', 'Tất cả'), *GROUPS])

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['product'].choices = [('', 'Tất cả'), *Product.objects.order_by('created_at', 'code').values_list('code', 'name')]
        for field in self.fields.values():
            field.error_messages.update(required='Không được để trống', invalid='Điều kiện báo cáo không hợp lệ!', invalid_choice='Điều kiện báo cáo không hợp lệ!')
        if self.is_bound and self.data.get('period') != 'custom':
            self.fields['start'].disabled = True
            self.fields['end'].disabled = True

    def clean(self):
        data = super().clean()
        period = data.get('period')
        if not period:
            return data
        today = timezone.localdate()
        if period == 'custom':
            for key in ('start', 'end'):
                if not data.get(key) and key not in self.errors:
                    self.add_error(key, 'Không được để trống')
            first, last = data.get('start'), data.get('end')
            if first and last and first > last:
                self.add_error('end', 'Điều kiện báo cáo không hợp lệ!')
        elif period == 'week':
            first = today - timedelta(days=today.weekday())
            last = first + timedelta(days=6)
        else:
            month = today.month if period == 'month' else ((today.month - 1) // 3) * 3 + 1
            final_month = month if period == 'month' else month + 2
            first = date(today.year, month, 1)
            last = date(today.year, final_month, calendar.monthrange(today.year, final_month)[1])
        if not self.errors:
            data['first'], data['last'] = first, last
        return data

    def parameters(self):
        data = self.cleaned_data
        result = {key: data.get(key, '') for key in ('period', 'product', 'group')}
        if data['period'] == 'custom':
            result.update(start=data['first'].strftime('%d/%m/%Y'), end=data['last'].strftime('%d/%m/%Y'))
        return result
