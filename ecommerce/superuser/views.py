from django.shortcuts import render
from customer.models import Product
from utils.decorators import allowed_roles
from django.contrib.auth import get_user_model

User = get_user_model()

@allowed_roles(["Admin"])
def total_products(request):
    products = Product.objects.all()
    return render(request , 'admin_dashboard.html', {"products": products})

@allowed_roles(["Admin"])
def vendor_products(request , created_by):
    user = User.objects.get(username = created_by)
    products = Product.objects.filter(created_by = user)
    return render(request , 'vendor_products.html', {"products": products , "vendor": created_by.capitalize()})



