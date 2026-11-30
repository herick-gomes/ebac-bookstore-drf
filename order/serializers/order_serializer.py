from decimal import Decimal

from rest_framework import serializers

from order.models import Order
from product.models import Product
from product.serializers import ProductSerializer


class OrderSerializer(serializers.ModelSerializer):
    products = ProductSerializer(
        many=True,
        read_only=True,
    )

    product_ids = serializers.PrimaryKeyRelatedField(
        source="products",
        queryset=Product.objects.all(),
        many=True,
        write_only=True,
        allow_empty=False,
    )

    total = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = (
            "id",
            "user",
            "products",
            "product_ids",
            "total",
        )

    def get_total(self, obj):
        return sum(
            (product.price for product in obj.products.all()),
            Decimal("0.00"),
        )
