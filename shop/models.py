from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


class Category(models.Model):
    """A group of bouquets: Roses, Tulips, Wedding ..."""

    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("shop:category_detail", args=[self.pk])


class Bouquet(models.Model):
    """A product in the shop. Every bouquet belongs to ONE category."""

    # ForeignKey = "many bouquets -> one category"
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,        # delete category -> its bouquets are deleted too
        related_name="bouquets",         # category.bouquets.all()
    )
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    stock = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    is_available = models.BooleanField(default=True)
    image = models.ImageField(upload_to="bouquets/", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("shop:bouquet_detail", args=[self.pk])


class Order(models.Model):
    """An order made by a registered user."""

    STATUS_NEW = "new"
    STATUS_CHOICES = [
        ("new", "New"),
        ("confirmed", "Confirmed"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
    ]

    # ForeignKey to Django's built-in User: one user -> many orders
    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )
    address = models.CharField(max_length=255)
    phone = models.CharField(max_length=30)
    delivery_date = models.DateField()
    note = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
    is_paid = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order #{self.pk} ({self.customer})"

    def get_absolute_url(self):
        return reverse("shop:order_detail", args=[self.pk])

    @property
    def total(self):
        return sum((item.subtotal for item in self.items.all()), Decimal("0"))

    @property
    def is_editable(self):
        """A customer can change an order only while it is still new."""
        return self.status == self.STATUS_NEW


class OrderItem(models.Model):
    """One line of an order: which bouquet and how many.
    It connects Order and Bouquet (many-to-many through this model)."""

    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    bouquet = models.ForeignKey(Bouquet, on_delete=models.PROTECT, related_name="order_items")
    quantity = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    # Price is copied at the moment of ordering, so later price changes
    # do not change old orders.
    price = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["order", "bouquet"], name="unique_bouquet_per_order"),
        ]

    def __str__(self):
        return f"{self.quantity} x {self.bouquet}"

    @property
    def subtotal(self):
        return self.price * self.quantity
