from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    # register/ (our view) + login/, logout/, password_reset/ ... (Django's views)
    path("", include("accounts.urls")),
    # login form for the browsable REST API page
    path("api-auth/", include("rest_framework.urls")),
    # the shop: bouquets, categories, orders, api/
    path("", include("shop.urls")),
]

# Show uploaded bouquet photos while developing (DEBUG=True)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
