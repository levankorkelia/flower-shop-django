"""
Automatic tests.  Run:  python manage.py test
Django creates a separate, empty test database, so real data is not touched.
"""

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core import mail
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from .models import Bouquet, Category, Order, OrderItem


class BaseTestCase(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Roses")
        self.bouquet = Bouquet.objects.create(
            category=self.category, name="Red Romance", price=Decimal("100.00"), stock=5
        )
        self.user = User.objects.create_user("nino", "nino@example.com", "StrongPass123!")
        self.other = User.objects.create_user("giorgi", "giorgi@example.com", "StrongPass123!")
        self.staff = User.objects.create_user("admin", "admin@example.com", "StrongPass123!",
                                              is_staff=True)
        self.tomorrow = timezone.localdate() + timedelta(days=1)


class PublicPagesTests(BaseTestCase):
    def test_pages_open_for_guests(self):
        for url in [reverse("shop:home"), reverse("shop:bouquet_list"),
                    reverse("shop:bouquet_detail", args=[self.bouquet.pk]),
                    reverse("shop:category_list"),
                    reverse("shop:category_detail", args=[self.category.pk])]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_search_and_pagination(self):
        for i in range(10):
            Bouquet.objects.create(category=self.category, name=f"Tulip {i}", price=10, stock=1)
        response = self.client.get(reverse("shop:bouquet_list"), {"q": "tulip"})
        self.assertEqual(response.context["page_obj"].paginator.count, 10)
        self.assertEqual(len(response.context["page_obj"]), 6)
        response = self.client.get(reverse("shop:bouquet_list"), {"q": "tulip", "page": 2})
        self.assertEqual(len(response.context["page_obj"]), 4)


class AccessControlTests(BaseTestCase):
    def test_guest_is_sent_to_login(self):
        response = self.client.get(reverse("shop:order_list"))
        self.assertRedirects(response, reverse("login") + "?next=" + reverse("shop:order_list"))

    def test_customer_cannot_create_bouquet(self):
        self.client.login(username="nino", password="StrongPass123!")
        response = self.client.get(reverse("shop:bouquet_create"))
        self.assertEqual(response.status_code, 302)

    def test_customer_cannot_open_other_users_order(self):
        order = Order.objects.create(customer=self.other, address="A", phone="1",
                                     delivery_date=self.tomorrow)
        self.client.login(username="nino", password="StrongPass123!")
        self.assertEqual(self.client.get(order.get_absolute_url()).status_code, 404)


class BouquetCrudTests(BaseTestCase):
    def test_staff_full_crud(self):
        self.client.login(username="admin", password="StrongPass123!")
        # CREATE
        self.client.post(reverse("shop:bouquet_create"), {
            "category": self.category.pk, "name": "New one", "description": "",
            "price": "50.00", "stock": 3, "is_available": "on",
        })
        bouquet = Bouquet.objects.get(name="New one")
        # UPDATE
        self.client.post(reverse("shop:bouquet_update", args=[bouquet.pk]), {
            "category": self.category.pk, "name": "Renamed", "description": "",
            "price": "55.00", "stock": 3, "is_available": "on",
        })
        bouquet.refresh_from_db()
        self.assertEqual(bouquet.name, "Renamed")
        # DELETE
        self.client.post(reverse("shop:bouquet_delete", args=[bouquet.pk]))
        self.assertFalse(Bouquet.objects.filter(pk=bouquet.pk).exists())


class OrderFlowTests(BaseTestCase):
    def test_customer_creates_order_and_items(self):
        self.client.login(username="nino", password="StrongPass123!")
        self.client.post(reverse("shop:order_create"), {
            "address": "Rustaveli 1", "phone": "555", "delivery_date": self.tomorrow,
            "bouquet": self.bouquet.pk,
        })
        order = Order.objects.get(customer=self.user)
        self.assertEqual(order.items.count(), 1)

        # add the same bouquet again -> quantity grows, no duplicate line
        self.client.post(reverse("shop:order_item_add", args=[order.pk]),
                         {"bouquet": self.bouquet.pk, "quantity": 2})
        item = order.items.get()
        self.assertEqual(item.quantity, 3)
        self.assertEqual(order.total, Decimal("300.00"))

        # more than in stock -> error
        self.client.post(reverse("shop:order_item_add", args=[order.pk]),
                         {"bouquet": self.bouquet.pk, "quantity": 10})
        item.refresh_from_db()
        self.assertEqual(item.quantity, 3)

        # delete the line, then the order
        self.client.post(reverse("shop:order_item_delete", args=[item.pk]))
        self.assertFalse(OrderItem.objects.exists())
        self.client.post(reverse("shop:order_delete", args=[order.pk]))
        self.assertFalse(Order.objects.exists())

    def test_past_delivery_date_is_rejected(self):
        self.client.login(username="nino", password="StrongPass123!")
        response = self.client.post(reverse("shop:order_create"), {
            "address": "A", "phone": "1",
            "delivery_date": timezone.localdate() - timedelta(days=1),
        })
        self.assertContains(response, "cannot be in the past")


class AuthTests(TestCase):
    def test_register_login_logout(self):
        response = self.client.post(reverse("register"), {
            "username": "luka", "email": "luka@example.com",
            "password1": "VeryStrong123!", "password2": "VeryStrong123!",
        })
        self.assertRedirects(response, reverse("shop:home"))
        self.assertTrue(User.objects.filter(username="luka").exists())
        self.client.post(reverse("logout"))
        self.assertTrue(self.client.login(username="luka", password="VeryStrong123!"))

    def test_password_reset_sends_email(self):
        User.objects.create_user("luka", "luka@example.com", "VeryStrong123!")
        self.client.post(reverse("password_reset"), {"email": "luka@example.com"})
        self.assertEqual(len(mail.outbox), 1)


class ApiTests(BaseTestCase):
    def setUp(self):
        super().setUp()
        self.api = APIClient()
        self.list_url = reverse("shop:api-bouquet-list")
        self.payload = {"category": self.category.pk, "name": "API bouquet",
                        "price": "40.00", "stock": 2, "is_available": True}

    def test_anyone_can_read(self):
        response = self.api.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["results"][0]["category_name"], "Roses")

    def test_customer_cannot_write(self):
        self.api.force_authenticate(self.user)
        self.assertEqual(self.api.post(self.list_url, self.payload).status_code, 403)

    def test_staff_crud(self):
        self.api.force_authenticate(self.staff)
        response = self.api.post(self.list_url, self.payload)                    # POST
        self.assertEqual(response.status_code, 201)
        detail = reverse("shop:api-bouquet-detail", args=[response.data["id"]])
        self.assertEqual(self.api.get(detail).status_code, 200)                  # GET one
        response = self.api.put(detail, {**self.payload, "price": "45.00"})       # PUT
        self.assertEqual(response.data["price"], "45.00")
        response = self.api.patch(detail, {"stock": 7})                          # PATCH
        self.assertEqual(response.data["stock"], 7)
        self.assertEqual(self.api.delete(detail).status_code, 204)               # DELETE

    def test_validation(self):
        self.api.force_authenticate(self.staff)
        response = self.api.post(self.list_url, {**self.payload, "price": "-5"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("price", response.data)
        response = self.api.post(self.list_url, {**self.payload, "stock": 0})
        self.assertIn("is_available", response.data)
