import datetime

from django import forms


class AddDealForm(forms.Form):
    title = forms.CharField(
        label="Название сделки",
        max_length=255,
        required=True,
        error_messages={
            "required": "Пожалуйста, введите название сделки",
            "max_length": "Название слишком длинное (максимум 255 символов)",
        },
    )
    opportunity = forms.FloatField(
        label="Сумма сделки",
        required=True,
        min_value=0.0,
        error_messages={
            "required": "Пожалуйста, укажите сумму сделки",
            "min_value": "Сумма не может быть отрицательной",
        },
    )
    close_date = forms.DateField(
        label="Дата закрытия сделки", widget=forms.DateInput(attrs={"type": "date"})
    )
    company_country = forms.CharField(label="Страна компании", max_length=255)

    def clean_close_date(self):
        date = self.cleaned_data.get("close_date")
        if date and date < datetime.date.today():
            raise forms.ValidationError("Дата закрытия не может быть в прошлом")
        return date
