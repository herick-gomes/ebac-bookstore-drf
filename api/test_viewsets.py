from decimal import Decimal

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from order.factories import OrderFactory, UserFactory
from order.models import Order
from product.factories import CategoryFactory, ProductFactory
from product.models import Category, Product


class CategoryViewSetTests(APITestCase):

    def setUp(self):
        self.category = CategoryFactory()

    def test_listagem_e_detalhe(self):
        response = self.client.get(reverse("category-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)

        response = self.client.get(
            reverse("category-detail", args=[self.category.pk])
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], self.category.pk)

    def test_criacao(self):
        response = self.client.post(
            reverse("category-list"),
            {"title": "Tecnologia", "slug": "tecnologia"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Category.objects.filter(slug="tecnologia").exists())

    def test_atualizacao(self):
        response = self.client.patch(
            reverse("category-detail", args=[self.category.pk]),
            {"title": "Categoria atualizada"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.category.refresh_from_db()
        self.assertEqual(self.category.title, "Categoria atualizada")

    def test_exclusao(self):
        response = self.client.delete(
            reverse("category-detail", args=[self.category.pk])
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Category.objects.filter(pk=self.category.pk).exists())

    def test_dados_invalidos(self):
        response = self.client.post(
            reverse("category-list"),
            {"title": "Sem slug"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("slug", response.data)


class ProductViewSetTests(APITestCase):

    def setUp(self):
        self.category = CategoryFactory()
        self.product = ProductFactory()
        self.product.categories.add(self.category)

    def test_listagem_e_detalhe(self):
        response = self.client.get(reverse("product-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)

        response = self.client.get(
            reverse("product-detail", args=[self.product.pk])
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["categories"][0]["id"],
            self.category.pk,
        )

    def test_criacao_com_categoria(self):
        response = self.client.post(
            reverse("product-list"),
            {
                "title": "Livro Django",
                "price": "89.90",
                "category_ids": [self.category.pk],
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        product = Product.objects.get(pk=response.data["id"])
        self.assertIn(self.category, product.categories.all())

    def test_atualizacao(self):
        response = self.client.patch(
            reverse("product-detail", args=[self.product.pk]),
            {"price": "99.90"},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.product.refresh_from_db()
        self.assertEqual(self.product.price, Decimal("99.90"))

    def test_exclusao(self):
        response = self.client.delete(
            reverse("product-detail", args=[self.product.pk])
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Product.objects.filter(pk=self.product.pk).exists())

    def test_categoria_inexistente(self):
        response = self.client.post(
            reverse("product-list"),
            {
                "title": "Livro inválido",
                "price": "49.90",
                "category_ids": [999999],
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class OrderViewSetTests(APITestCase):

    def setUp(self):
        self.user = UserFactory()
        self.product = ProductFactory(price="49.90")
        self.order = OrderFactory(
            user=self.user,
            products=[self.product],
        )

    def test_listagem_e_detalhe(self):
        response = self.client.get(reverse("order-list"))
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(len(response.data["results"]), 1)

        response = self.client.get(
            reverse("order-detail", args=[self.order.pk])
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            Decimal(str(response.data["total"])),
            Decimal("49.90"),
        )

    def test_criacao_com_produtos(self):
        response = self.client.post(
            reverse("order-list"),
            {
                "user": self.user.pk,
                "product_ids": [self.product.pk],
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        order = Order.objects.get(pk=response.data["id"])
        self.assertEqual(order.user, self.user)
        self.assertIn(self.product, order.products.all())

    def test_atualizacao_dos_produtos(self):
        novo_produto = ProductFactory(price="29.90")

        response = self.client.patch(
            reverse("order-detail", args=[self.order.pk]),
            {"product_ids": [novo_produto.pk]},
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            list(self.order.products.all()),
            [novo_produto],
        )

    def test_exclusao(self):
        response = self.client.delete(
            reverse("order-detail", args=[self.order.pk])
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Order.objects.filter(pk=self.order.pk).exists())

    def test_pedido_sem_produtos(self):
        response = self.client.post(
            reverse("order-list"),
            {
                "user": self.user.pk,
                "product_ids": [],
            },
            format="json",
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("product_ids", response.data)


class PaginationTests(APITestCase):

    def test_categorias_divididas_em_paginas(self):
        categorias = CategoryFactory.create_batch(12)
        url = reverse("category-list")

        primeira = self.client.get(url)
        self.assertEqual(primeira.status_code, status.HTTP_200_OK)
        self.assertEqual(primeira.data["count"], 12)
        self.assertEqual(len(primeira.data["results"]), 10)
        self.assertIsNone(primeira.data["previous"])
        self.assertIn("page=2", primeira.data["next"])
        self.assertEqual(
            [item["id"] for item in primeira.data["results"]],
            [categoria.pk for categoria in categorias[:10]],
        )

        segunda = self.client.get(url, {"page": 2})
        self.assertEqual(segunda.status_code, status.HTTP_200_OK)
        self.assertEqual(segunda.data["count"], 12)
        self.assertEqual(len(segunda.data["results"]), 2)
        self.assertIsNone(segunda.data["next"])
        self.assertIsNotNone(segunda.data["previous"])
        self.assertEqual(
            [item["id"] for item in segunda.data["results"]],
            [categoria.pk for categoria in categorias[10:]],
        )

    def test_produtos_divididos_em_paginas(self):
        ProductFactory.create_batch(11)
        url = reverse("product-list")

        primeira = self.client.get(url)
        segunda = self.client.get(url, {"page": 2})

        self.assertEqual(primeira.status_code, status.HTTP_200_OK)
        self.assertEqual(primeira.data["count"], 11)
        self.assertEqual(len(primeira.data["results"]), 10)
        self.assertEqual(segunda.status_code, status.HTTP_200_OK)
        self.assertEqual(len(segunda.data["results"]), 1)
        self.assertNotEqual(
            primeira.data["results"][0]["id"],
            segunda.data["results"][0]["id"],
        )

    def test_pedidos_divididos_em_paginas(self):
        usuario = UserFactory()
        produto = ProductFactory()
        OrderFactory.create_batch(11, user=usuario, products=[produto])
        url = reverse("order-list")

        primeira = self.client.get(url)
        segunda = self.client.get(url, {"page": 2})

        self.assertEqual(primeira.status_code, status.HTTP_200_OK)
        self.assertEqual(primeira.data["count"], 11)
        self.assertEqual(len(primeira.data["results"]), 10)
        self.assertEqual(segunda.status_code, status.HTTP_200_OK)
        self.assertEqual(len(segunda.data["results"]), 1)
        self.assertIsNone(segunda.data["next"])

    def test_pagina_inexistente_retorna_404(self):
        CategoryFactory()
        resposta = self.client.get(reverse("category-list"), {"page": 99})
        self.assertEqual(resposta.status_code, status.HTTP_404_NOT_FOUND)
