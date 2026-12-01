from decimal import Decimal
from django.test import TestCase

from product.models import Category, Product


class CategoryModelTests(TestCase):
    def test_cria_categoria_com_campos_corretos(self):
        categoria = Category.objects.create(
            title="Programação",
            slug="programacao",
            active=True,
        )
        categoria.full_clean()
        self.assertEqual(categoria.slug, "programacao")
        self.assertTrue(categoria.active)


class ProductModelTests(TestCase):
    def test_cria_produto_e_relaciona_categoria(self):
        categoria = Category.objects.create(
            title="Python",
            slug="python",
        )
        produto = Product.objects.create(
            title="Livro Django",
            price=Decimal("89.90"),
        )
        produto.categories.add(categoria)
        produto.full_clean()

        self.assertEqual(produto.price, Decimal("89.90"))
        self.assertIn(categoria, produto.categories.all())
