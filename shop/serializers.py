"""
Serializers turn model objects into JSON (for GET)
and check + turn JSON into model objects (for POST / PUT / PATCH).
"""

from rest_framework import serializers

from .models import Bouquet, Category


class CategorySerializer(serializers.ModelSerializer):
    bouquet_count = serializers.IntegerField(source="bouquets.count", read_only=True)

    class Meta:
        model = Category
        fields = ["id", "name", "description", "bouquet_count", "created_at"]
        read_only_fields = ["created_at"]

    def validate_name(self, value):
        value = value.strip()
        if len(value) < 2:
            raise serializers.ValidationError("Name must have at least 2 characters.")
        return value


class BouquetSerializer(serializers.ModelSerializer):
    # Extra read-only field: shows the category name next to its id
    category_name = serializers.CharField(source="category.name", read_only=True)

    class Meta:
        model = Bouquet
        fields = [
            "id", "category", "category_name", "name", "description",
            "price", "stock", "is_available", "image", "created_at", "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]

    # --- validation of one field: validate_<field_name> ---
    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError("Price must be greater than 0.")
        if value > 10000:
            raise serializers.ValidationError("Price cannot be more than 10000.")
        return value

    def validate_stock(self, value):
        if value < 0:
            raise serializers.ValidationError("Stock cannot be negative.")
        return value

    def validate_name(self, value):
        value = value.strip()
        if len(value) < 3:
            raise serializers.ValidationError("Name must have at least 3 characters.")
        return value

    # --- validation of several fields together ---
    def validate(self, data):
        # On PATCH some fields can be missing, so take the old value from the instance
        stock = data.get("stock", getattr(self.instance, "stock", 0))
        is_available = data.get("is_available", getattr(self.instance, "is_available", True))
        if is_available and stock == 0:
            raise serializers.ValidationError(
                {"is_available": "A bouquet with 0 in stock cannot be available."}
            )
        return data
