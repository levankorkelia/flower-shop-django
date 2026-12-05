from django.contrib import admin

from .models import Bouquet, Category, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["name", "created_at"]
    search_fields = ["name"]
    ordering = ["name"]


@admin.register(Bouquet)
class BouquetAdmin(admin.ModelAdmin):
    list_display = ["name", "category", "price", "stock", "is_available"]
    list_filter = ["category", "is_available"]
    list_editable = ["price", "stock", "is_available"]
    search_fields = ["name", "description"]
    ordering = ["name"]


class OrderItemInline(admin.TabularInline):
    """Shows the order lines inside the order page."""
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ["id", "customer", "delivery_date", "status", "is_paid", "created_at"]
    list_filter = ["status", "is_paid", "delivery_date"]
    search_fields = ["customer__username", "address", "phone"]
    ordering = ["-created_at"]
    inlines = [OrderItemInline]


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ["order", "bouquet", "quantity", "price"]
    list_filter = ["bouquet__category"]
    search_fields = ["bouquet__name"]
    ordering = ["order"]
