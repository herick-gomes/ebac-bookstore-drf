from django.contrib.auth import get_user_model
from django.test import TestCase

from order.models import Order
from order.serializers import OrderSerializer
from product.factories import CategoryFactory, ProductFactory


class OrderSerializerTests(TestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="cliente_teste",
            password="senha_teste_123",
        )
        self.product = ProductFactory()
        self.category = CategoryFactory()
        self.product.categories.add(self.category)

    def dados_validos(self):
        return {
            "user": self.user.pk,
            "product_ids": [self.product.pk],
        }

    def test_aceita_pedido_valido(self):
        serializer = OrderSerializer(data=self.dados_validos())

        self.assertTrue(serializer.is_valid(), serializer.errors)

    def test_cria_pedido_com_produto_e_usuario(self):
        serializer = OrderSerializer(data=self.dados_validos())

        self.assertTrue(serializer.is_valid(), serializer.errors)
        order = serializer.save()

        self.assertTrue(Order.objects.filter(pk=order.pk).exists())
        self.assertEqual(order.user, self.user)
        self.assertEqual(order.products.count(), 1)
        self.assertEqual(order.products.first(), self.product)

    def test_retorna_campos_esperados(self):
        order = Order.objects.create(user=self.user)
        order.products.add(self.product)

        data = OrderSerializer(order).data

        self.assertEqual(
            set(data),
            {"id", "user", "products", "total"},
        )

    def test_representa_produto_e_categoria(self):
        order = Order.objects.create(user=self.user)
        order.products.add(self.product)

        data = OrderSerializer(order).data

        self.assertEqual(data["user"], self.user.pk)
        self.assertEqual(
            data["products"][0]["id"],
            self.product.pk,
        )
        self.assertEqual(
            data["products"][0]["categories"][0]["id"],
            self.category.pk,
        )

    def test_rejeita_campos_obrigatorios_ausentes(self):
        serializer = OrderSerializer(data={})

        self.assertFalse(serializer.is_valid())
        self.assertIn("user", serializer.errors)
        self.assertIn("product_ids", serializer.errors)

    def test_rejeita_usuario_inexistente(self):
        dados = self.dados_validos()
        dados["user"] = 999999

        serializer = OrderSerializer(data=dados)

        self.assertFalse(serializer.is_valid())
        self.assertIn("user", serializer.errors)

    def test_rejeita_produto_inexistente(self):
        dados = self.dados_validos()
        dados["product_ids"] = [999999]

        serializer = OrderSerializer(data=dados)

        self.assertFalse(serializer.is_valid())
        self.assertIn("product_ids", serializer.errors)

    def test_rejeita_pedido_sem_produtos(self):
        dados = self.dados_validos()
        dados["product_ids"] = []

        serializer = OrderSerializer(data=dados)

        self.assertFalse(serializer.is_valid())
        self.assertIn("product_ids", serializer.errors)

from decimal import Decimal

from order.factories import OrderFactory
from product.factories import ProductFactory


class OrderFactoryTotalTests(TestCase):

    def test_factory_cria_pedido_com_produtos(self):
        product = ProductFactory(price="25.50")
        order = OrderFactory(products=[product])

        self.assertEqual(order.products.count(), 1)
        self.assertEqual(order.products.first(), product)
        self.assertIsNotNone(order.user_id)

    def test_total_soma_precos_dos_produtos(self):
        primeiro = ProductFactory(price="12.50")
        segundo = ProductFactory(price="19.90")

        order = OrderFactory(
            products=[primeiro, segundo]
        )

        data = OrderSerializer(order).data

        self.assertEqual(
            Decimal(str(data["total"])),
            Decimal("32.40"),
        )

    def test_pedido_sem_produtos_total_zero(self):
        order = OrderFactory()

        data = OrderSerializer(order).data

        self.assertEqual(
            Decimal(str(data["total"])),
            Decimal("0.00"),
        )
