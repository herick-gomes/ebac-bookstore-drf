from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from .category import Category


class Product(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    active = models.BooleanField(default=True)
    categories = models.ManyToManyField(
        Category,
        related_name="products",
        blank=True,
    )

    def __str__(self):
        return self.title
