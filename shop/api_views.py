"""
REST API built with Django REST Framework.

ModelViewSet gives full CRUD automatically:
    GET     /api/bouquets/        -> list
    POST    /api/bouquets/        -> create
    GET     /api/bouquets/5/      -> retrieve
    PUT     /api/bouquets/5/      -> full update
    PATCH   /api/bouquets/5/      -> partial update
    DELETE  /api/bouquets/5/      -> delete
"""

from rest_framework import permissions, viewsets

from .models import Bouquet, Category
from .serializers import BouquetSerializer, CategorySerializer


class IsStaffOrReadOnly(permissions.BasePermission):
    """Everyone can read (GET). Only staff users can change data."""

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:   # GET, HEAD, OPTIONS
            return True
        return bool(request.user and request.user.is_staff)


class BouquetViewSet(viewsets.ModelViewSet):
    queryset = Bouquet.objects.select_related("category").order_by("id")
    serializer_class = BouquetSerializer
    permission_classes = [IsStaffOrReadOnly]

    def get_queryset(self):
        # Optional filter: /api/bouquets/?category=2
        queryset = super().get_queryset()
        category = self.request.query_params.get("category")
        if category and category.isdigit():
            queryset = queryset.filter(category_id=category)
        return queryset


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.order_by("id")
    serializer_class = CategorySerializer
    permission_classes = [IsStaffOrReadOnly]
