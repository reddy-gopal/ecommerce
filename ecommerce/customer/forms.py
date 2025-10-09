from django import forms
from .models import Product
from django.core.exceptions import ValidationError
class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['title', "description", 'price']
        
    def clean_price(self, value):
        if self.price < 0:
            raise ValidationError("Price must be positive")
        return value
