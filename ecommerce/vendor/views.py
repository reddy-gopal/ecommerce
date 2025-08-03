from django.shortcuts import render, redirect
from customer.models import Product
from customer.serializers import ProductSerializer
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from customer.serializers import ProductSerializer
from utils.decorators import allowed_roles


@login_required
@allowed_roles(['Vendor' , "Admin"])
def create_product(request):
    if request.method == 'POST':
        data = request.POST.copy()
        files = request.FILES.getlist('uploaded_images') 

        mutable_data = data.copy()
        mutable_data.setlist('uploaded_images', files)

        serializer = ProductSerializer(data=mutable_data, context={'request': request})

        if serializer.is_valid():
            serializer.save()
            return redirect('products_list')  
        else:
            return render(request, 'create_product.html', {
                'errors': serializer.errors
            })

    return render(request, 'create_product.html')


from django.shortcuts import get_object_or_404


@allowed_roles(["Admin", "Vendor"])
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)

    if request.method == 'POST':
        data = request.POST.copy()
        files = request.FILES.getlist('uploaded_images')

        mutable_data = data.copy()
        mutable_data.setlist('uploaded_images', files)

        serializer = ProductSerializer(
            instance=product,  
            data=mutable_data,
            context={'request': request},
            partial=True  
        )

        if serializer.is_valid():
            serializer.save()
            return redirect('products_list')
        else:
            return render(request, 'create_product.html', {
                'errors': serializer.errors,
                'product': product
            })

    return render(request, 'edit_product.html', {'product': product})




    

        


@allowed_roles(['Vendor', 'Admin'])
def user_products(request):
    if request.user.profile.role.lower() == "admin":
        products = Product.objects.all()  
    else:
        products = Product.objects.filter(created_by=request.user)  # Vendor sees only their products
    return render(request, 'product_list.html', {"products": products})
