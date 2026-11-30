from django.test import TestCase

from product.factories import CategoryFactory, ProductFactory
from product.models import Category, Product
from product.serializers import CategorySerializer, ProductSerializer


class CategorySerializerTests(TestCase):

    def test_serializa_campos_esperados(self):
        category = CategoryFactory()
        data = CategorySerializer(category).data

        self.assertEqual(
            set(data),
            {"id", "title", "slug", "description", "active"},
        )
        self.assertEqual(data["title"], category.title)

    def test_aceita_e_cria_categoria_valida(self):
        serializer = CategorySerializer(data={
            "title": "Romance",
            "slug": "romance",
        })

        self.assertTrue(serializer.is_valid(), serializer.errors)
        category = serializer.save()

        self.assertTrue(Category.objects.filter(pk=category.pk).exists())
        self.assertTrue(category.active)

    def test_rejeita_campos_obrigatorios_ausentes(self):
        serializer = CategorySerializer(data={})

        self.assertFalse(serializer.is_valid())
        self.assertIn("title", serializer.errors)
        self.assertIn("slug", serializer.errors)

    def test_rejeita_slug_duplicado(self):
        CategoryFactory(slug="ficcao")

        serializer = CategorySerializer(data={
            "title": "Outra categoria",
            "slug": "ficcao",
        })

        self.assertFalse(serializer.is_valid())
        self.assertIn("slug", serializer.errors)

    def test_rejeita_titulo_vazio(self):
        serializer = CategorySerializer(data={
            "title": "",
            "slug": "categoria-valida",
        })

        self.assertFalse(serializer.is_valid())
        self.assertIn("title", serializer.errors)


class ProductSerializerTests(TestCase):

    def setUp(self):
        self.category = CategoryFactory()

    def dados_validos(self):
        return {
            "title": "Livro Django",
            "description": "Aprendendo Django REST Framework",
            "price": "59.90",
            "active": True,
            "category_ids": [self.category.pk],
        }

    def test_aceita_dados_validos(self):
        serializer = ProductSerializer(data=self.dados_validos())

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_cria_produto_com_categoria(self):
        serializer = ProductSerializer(data=self.dados_validos())

        self.assertTrue(serializer.is_valid(), serializer.errors)
        product = serializer.save()

        self.assertTrue(Product.objects.filter(pk=product.pk).exists())
        self.assertEqual(product.categories.count(), 1)
        self.assertEqual(product.categories.first(), self.category)

    def test_retorna_campos_esperados(self):
        product = ProductFactory()
        data = ProductSerializer(product).data

        self.assertEqual(
            set(data),
            {
                "id", "title", "description",
                "price", "active", "categories",
            },
        )

    def test_representa_categoria_aninhada(self):
        product = ProductFactory()
        product.categories.add(self.category)

        data = ProductSerializer(product).data

        self.assertEqual(len(data["categories"]), 1)
        self.assertEqual(
            data["categories"][0]["id"],
            self.category.pk,
        )
        self.assertEqual(
            data["categories"][0]["slug"],
            self.category.slug,
        )

    def test_rejeita_campos_obrigatorios_ausentes(self):
        serializer = ProductSerializer(data={})

        self.assertFalse(serializer.is_valid())
        self.assertIn("title", serializer.errors)
        self.assertIn("price", serializer.errors)

    def test_rejeita_preco_negativo(self):
        dados = self.dados_validos()
        dados["price"] = "-10.00"

        serializer = ProductSerializer(data=dados)

        self.assertFalse(serializer.is_valid())
        self.assertIn("price", serializer.errors)

    def test_rejeita_preco_invalido(self):
        dados = self.dados_validos()
        dados["price"] = "valor-invalido"

        serializer = ProductSerializer(data=dados)

        self.assertFalse(serializer.is_valid())
        self.assertIn("price", serializer.errors)

    def test_rejeita_categoria_inexistente(self):
        dados = self.dados_validos()
        dados["category_ids"] = [999999]

        serializer = ProductSerializer(data=dados)

        self.assertFalse(serializer.is_valid())
        self.assertIn("category_ids", serializer.errors)

    def test_atualiza_relacionamento_com_categorias(self):
        product = ProductFactory()
        outra = CategoryFactory()

        serializer = ProductSerializer(
            product,
            data={"category_ids": [outra.pk]},
            partial=True,
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()

        self.assertEqual(
            list(product.categories.values_list("pk", flat=True)),
            [outra.pk],
        )
