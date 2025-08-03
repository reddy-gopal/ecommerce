from django.urls import path
from .views import list_products, login_view, register_view, logout_view, dashboard_view, not_authorized, add_to_cart, my_orders , cart_view , view_product
from vendor.views import create_product , user_products, edit_product
from superuser.views import total_products, vendor_products
from . import views
urlpatterns = [
    path('dash/', dashboard_view, name= 'dashboard'),
    path('products/', list_products , name= 'products'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('product/create/', create_product , name = 'create_product'),
    path('myproducts/', user_products , name= 'products_list'),
    path('none/', not_authorized , name = 'not_authorized'),
    path('products/<int:product_id>/', add_to_cart , name = 'add_to_cart'),
    path("user/orders", my_orders , name= 'my_orders'),
    path('cart/', cart_view , name = 'cart'),
    path('place-order/', views.place_order_view, name='place_order'),
    path('order-product/', views.order_product, name='order_product'),
    path('order-success/<int:order_id>/', views.order_success_page, name='order_success_page'),
    path('order-failed/<int:order_id>/', views.order_failed_page, name='order_failed_page'),
    path('products/<int:product_id>/edit/', edit_product , name='edit_product'),
    path("admin/products", total_products , name='admin_dashboard'),
    path('admin/<str:created_by>/products',vendor_products , name='vendor_products'),
    path('product_view/<int:product_id>/', view_product , name= 'view_product'),
    path('cart/update/<int:item_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('cart/remove/<int:item_id>/', views.remove_from_cart, name='remove_from_cart'),
]