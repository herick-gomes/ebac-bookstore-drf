from rest_framework import serializers

from product.models import Category, Product
from .category_serializer import CategorySerializer


class ProductSerializer(serializers.ModelSerializer):
    categories = CategorySerializer(
        many=True,
        read_only=True,
    )
    category_ids = serializers.PrimaryKeyRelatedField(
        source="categories",
        queryset=Category.objects.all(),
        many=True,
        write_only=True,
        required=False,
    )

    class Meta:
        model = Product
        fields = (
            "id",
            "title",
            "description",
            "price",
            "active",
            "categories",
            "category_ids",
        )
