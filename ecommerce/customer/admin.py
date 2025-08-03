from django.contrib import admin

from .models import Order , OrderItem , Product , ProductImage , Cart , CartItem , Profile
from django.contrib.sessions.models import Session

admin.site.register(Session)

admin.site.register(OrderItem)
admin.site.register(Order)
admin.site.register(Product)
admin.site.register(ProductImage)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Profile)
