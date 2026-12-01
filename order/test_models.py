from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase

from order.models import Order
from product.models import Product


class OrderModelTests(TestCase):
    def test_cria_pedido_com_usuario_e_produto(self):
        usuario = get_user_model().objects.create_user(
            username="cliente_teste",
            password="senha-segura",
        )
        produto = Product.objects.create(
            title="Livro Python",
            price=Decimal("59.90"),
        )
        pedido = Order.objects.create(user=usuario)
        pedido.products.add(produto)

        self.assertEqual(pedido.user, usuario)
        self.assertIn(produto, pedido.products.all())
