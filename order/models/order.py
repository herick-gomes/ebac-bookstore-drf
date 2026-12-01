from django.conf import settings
from django.db import models

from product.models import Product


class Order(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookstore_orders",
    )
    products = models.ManyToManyField(
        Product,
        related_name="orders",
    )

    def __str__(self):
        return f"Order #{self.pk}"
