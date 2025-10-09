from django.shortcuts import render, redirect
from .models import Order , OrderItem , Product, ProductImage , Cart , CartItem
from django.views.decorators.csrf import csrf_exempt
from utils.decorators import allowed_roles


def dashboard_view(request):
    if request.user.is_authenticated:
        role = request.user.profile.role.lower()

        if role == 'vendor':
            return redirect('products_list') 
        elif role == 'customer':
            return redirect('products')      
        elif role == 'admin':
            return redirect('admin_dashboard') 
        else:
            messages.error(request, "Role not recognized.")
            return redirect('login')
    return redirect('login')

def not_authorized(request):
    return render(request , "not_authorized.html")


from django.core.paginator import Paginator
from django.core.cache import cache

@allowed_roles(["Customer", "Admin"])
def list_products(request):
    cache_key = 'products_list'
    data  = cache.get(cache_key)

    if not data:
        print("Fetching from DB")
        products = Product.objects.all().order_by('-id')
        data = list(products)
        cache.set(cache_key , data , timeout=60*5)

    print("Fetching from Cache")


    paginator = Paginator(data, 6)
    page_number = request.GET.get('page') 
    page_obj = paginator.get_page(page_number)

    return render(request, 'products.html', {
        'products': page_obj, 
        'page_obj': page_obj  
    })


from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        role = request.POST.get("role")

       
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already taken")
            return redirect("register")

    
        user = User.objects.create_user(username=username, email=email, password=password)
      
        user.profile.role = role.capitalize()

        user.profile.save()

        messages.success(request, "Account created successfully. Please log in.")
        return redirect("login")

    return render(request, "register.html")


@csrf_exempt
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')  
        else:
            messages.error(request, "Invalid username or password")
            return redirect("login")

    return render(request, "login.html")


def logout_view(request):
    logout(request)
    return redirect("login")


from django.http import JsonResponse

@allowed_roles(["Customer"])
def add_to_cart(request, product_id):
    product = Product.objects.get(pk=product_id)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    

    if cart.items.count() == 0:
        return JsonResponse({"Message": "Cart is empty"})

    if not created:
        cart_item.quantity += 1
        cart_item.save()
    total = cart.total_amount()
    print(total)
    
    return redirect('cart')



from django.shortcuts import render, get_object_or_404
from .models import Cart
@allowed_roles(["Customer"])
def cart_view(request):
    cart, created = Cart.objects.get_or_create(user = request.user)
    cart_items = cart.items.select_related('product')  # all CartItems with product
    total_amount = sum(item.product.price * item.quantity for item in cart_items)
    quantity_range = range(1, 11)  
    return render(request, "cart.html", {
        "cart_items": cart_items,
        "total_amount": total_amount,
        "quantity_range": quantity_range
    })



import stripe
from django.conf import settings
from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .models import Cart, Order, OrderItem, Product
from django.contrib.auth.decorators import login_required
from utils.decorators import allowed_roles

stripe.api_key = settings.STRIPE_SECRET_KEY

@login_required
@allowed_roles(["Customer"])
def place_order_view(request):
    cart = Cart.objects.get(user=request.user)
    return render(request, 'place_order.html', {
        "cart": cart,
        "stripe_publishable_key": settings.STRIPE_PUBLISHABLE_KEY
    })


@login_required
@allowed_roles(["Customer"])
def order_product(request):
   
    if request.method != "POST":
        return JsonResponse({"error": "Invalid request"}, status=400)

    cart = Cart.objects.get(user=request.user)
    if cart.items.count() == 0:
        return JsonResponse({"message": "Cart is empty"})

    total_amount = sum(item.product.price * item.quantity for item in cart.items.all())


    order = Order.objects.create(user=request.user)

    for cart_item in cart.items.all():
        OrderItem.objects.create(
            order=order,
            product=cart_item.product,
            quantity=cart_item.quantity,
            price_at_purchase=cart_item.product.price
        )

 
    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[{
            "price_data": {
                "currency": "inr",
                "product_data": {"name": f"Order #{order.id}"},
                "unit_amount": int(total_amount * 100),
            },
            "quantity": 1,
        }],
        mode="payment",
        success_url=request.build_absolute_uri(f"/customer/order-success/{order.id}/"),
        cancel_url=request.build_absolute_uri(f"/customer/order-failed/{order.id}/"),
    )

    order.stripe_session_id = session.id
    order.save()

    return JsonResponse({"sessionId": session.id})


@login_required
def order_success_page(request, order_id):

    order = Order.objects.get(id= order_id, user=request.user)
    order.status = "Paid"
    order.save()

    # Deduct stock
    for item in order.items.all():
        item.product.stock -= item.quantity
        item.product.save()

    # Clear cart
    Cart.objects.filter(user=order.user).first().items.all().delete()

    return render(request, 'order_success.html', {"order": order})


@login_required
def order_failed_page(request, order_id):
    
    order = Order.objects.get(id=order_id, user=request.user)
    order.status = "Cancelled"
    order.save()
    return render(request, 'order_failed.html', {"order": order})


@allowed_roles(["Customer", "Admin"])
def my_orders(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'my_orders.html', {"orders": orders})


@allowed_roles(["Customer"])
def view_product(request, product_id):
    product = Product.objects.get(pk=product_id)
    return render(request, 'product.html', {"product": product})



def update_cart_quantity(request, item_id):
    if request.method == "POST":
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        new_quantity = int(request.POST.get("quantity", 1))

        if new_quantity < 1:
            messages.warning(request, "Quantity must be at least 1.")
        else:
            cart_item.quantity = new_quantity
            cart_item.save()
            messages.success(request, f"Quantity updated to {new_quantity}.")

    return redirect("cart")  



def remove_from_cart(request, item_id):
    if request.method == "POST":
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        cart_item.delete()
        messages.success(request, "Item removed from cart.")

    return redirect("cart") 

