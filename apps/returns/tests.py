from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.accounts.tests import build_catalog
from apps.orders.models import Order, OrderItem
from apps.returns.models import ReturnRequest

User = get_user_model()


class CustomerReturnFlowTests(TestCase):
    def setUp(self):
        _, _, _, self.product = build_catalog()
        self.customer = User.objects.create_user(
            username="return-buyer",
            password="pass12345",
            user_type=User.UserType.CUSTOMER,
            email="return-buyer@example.com",
        )
        self.order = Order.objects.create(
            customer=self.customer,
            billing_full_name="Buyer",
            billing_phone="03001112222",
            billing_address="Street",
            billing_city="Karachi",
            shipping_full_name="Buyer",
            shipping_phone="03001112222",
            shipping_address="Street",
            shipping_city="Karachi",
            payment_method_code="cod",
            status=Order.Status.DELIVERED,
        )
        self.item = OrderItem.objects.create(
            order=self.order,
            product=self.product,
            sku=self.product.sku,
            product_name=self.product.name,
            quantity=2,
            unit_price=self.product.selling_price,
            total=self.product.selling_price * 2,
        )
        self.client.force_login(self.customer)

    def test_customer_can_submit_return_for_delivered_order(self):
        detail = self.client.get(reverse("orders_customer:detail", args=[self.order.pk]))
        self.assertContains(
            detail, reverse("returns_customer:create", args=[self.order.pk])
        )

        response = self.client.post(
            reverse("returns_customer:create", args=[self.order.pk]),
            {
                "reason": "Damaged item",
                "description": "Item arrived damaged",
                "item": [str(self.item.pk)],
                f"qty_{self.item.pk}": "1",
            },
        )

        return_request = ReturnRequest.objects.get(order=self.order)
        self.assertRedirects(
            response, reverse("returns_customer:detail", args=[return_request.pk])
        )
        self.assertEqual(return_request.customer, self.customer)
        self.assertEqual(return_request.status, ReturnRequest.Status.REQUESTED)
        returned_item = return_request.items.get()
        self.assertEqual(returned_item.order_item, self.item)
        self.assertEqual(returned_item.quantity, 1)

    def test_order_tracking_shows_return_option_for_customer(self):
        response = self.client.get(
            reverse("orders_customer:track"),
            {"order_number": self.order.order_number},
        )

        self.assertContains(
            response, reverse("returns_customer:create", args=[self.order.pk])
        )
        self.assertTrue(response.context["can_request_return"])
