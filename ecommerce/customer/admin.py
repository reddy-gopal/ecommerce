from django.contrib import admin

from .models import Order , OrderItem , Product , ProductImage , Cart , CartItem , Profile
from django.contrib.sessions.models import Session

admin.site.register(Session)

admin.site.register(OrderItem)
admin.site.register(Order)
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'description', 'price', 'stock')  
    list_filter = ('price',)  
    search_fields = ('title',)  

admin.site.register(ProductImage)
admin.site.register(Cart)
admin.site.register(CartItem)
admin.site.register(Profile)
