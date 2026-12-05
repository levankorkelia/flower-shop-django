from django.urls import include, path
from rest_framework.routers import DefaultRouter

from . import api_views, views

app_name = "shop"

# The router creates all API URLs for the ViewSets
router = DefaultRouter()
router.register("bouquets", api_views.BouquetViewSet, basename="api-bouquet")
router.register("categories", api_views.CategoryViewSet, basename="api-category")

urlpatterns = [
    path("", views.home, name="home"),

    # Bouquets
    path("bouquets/", views.bouquet_list, name="bouquet_list"),
    path("bouquets/create/", views.bouquet_create, name="bouquet_create"),
    path("bouquets/<int:pk>/", views.bouquet_detail, name="bouquet_detail"),
    path("bouquets/<int:pk>/update/", views.bouquet_update, name="bouquet_update"),
    path("bouquets/<int:pk>/delete/", views.bouquet_delete, name="bouquet_delete"),

    # Categories
    path("categories/", views.category_list, name="category_list"),
    path("categories/create/", views.category_create, name="category_create"),
    path("categories/<int:pk>/", views.category_detail, name="category_detail"),
    path("categories/<int:pk>/update/", views.category_update, name="category_update"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),

    # Orders
    path("orders/", views.order_list, name="order_list"),
    path("orders/create/", views.order_create, name="order_create"),
    path("orders/<int:pk>/", views.order_detail, name="order_detail"),
    path("orders/<int:pk>/update/", views.order_update, name="order_update"),
    path("orders/<int:pk>/delete/", views.order_delete, name="order_delete"),

    # Order items (lines of an order)
    path("orders/<int:order_pk>/items/add/", views.order_item_add, name="order_item_add"),
    path("order-items/<int:pk>/update/", views.order_item_update, name="order_item_update"),
    path("order-items/<int:pk>/delete/", views.order_item_delete, name="order_item_delete"),

    # REST API
    path("api/", include(router.urls)),
]
