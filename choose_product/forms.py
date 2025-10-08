from django import forms
from django.core.validators import MinValueValidator

class ProductIdForm(forms.Form):
    product_id = forms.IntegerField(label='ID товара',
                                    widget=forms.NumberInput(attrs={'class': 'form-control',
                                                                    "placeholder": ('Введите ID товара',
                                                                                    ),
                                                                    'min': 1,
                                                                    'step': 1,

                                                                    }),
    validators=[MinValueValidator(1)],
    help_text = "Введите ID товара из Битрикс24",
    )