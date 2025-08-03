from rest_framework import serializers
from .models import Cart , CartItem , Order, OrderItem , Product , ProductImage

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = '__all__'



class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many = True , read_only = True)
    uploaded_images = serializers.ListField(
        child = serializers.ImageField(max_length = 1000000),
        write_only = True
    )
    class Meta:
        model = Product
        fields = ['images', 'uploaded_images', 'title', 'stock', 'price' , 'description', 'created_by']
        read_only_fields = ['created_by']

    def create(self, validated_data):
        request = self.context.get('request')
        validated_data['created_by'] = request.user
        uploaded_images = validated_data.pop('uploaded_images')
        product = Product.objects.create(**validated_data)
        for img in uploaded_images:
            ProductImage.objects.create(image = img, product = product)
        return product

    

    
class CartSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Cart
        fields = '__all__'

  


class CartItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = CartItem
        fields = '__all__'

class OrderSerializer(serializers.ModelSerializer):
    class Meta:
        model = Order
        fields = '__all__'

class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = '__all__'