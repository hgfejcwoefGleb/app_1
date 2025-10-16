from django import forms
from django.core.validators import FileExtensionValidator


class ImportContactsForm(forms.Form):
    file = forms.FileField(
        label="Импортируемый файл",
        help_text="Загрузите csv или xlsx файл",
        validators=[FileExtensionValidator(allowed_extensions=["csv", "xlsx"])],
    )

    update_existing = forms.BooleanField(
        required=False, initial=True, label="Обновлять существующие контакты"
    )
