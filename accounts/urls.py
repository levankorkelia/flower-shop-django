from django.urls import include, path

from . import views

urlpatterns = [
    path("register/", views.register, name="register"),
    # Django's ready-made authentication views:
    #   login/  logout/  password_change/  password_reset/  reset/<uidb64>/<token>/ ...
    # Their templates are in templates/registration/
    path("", include("django.contrib.auth.urls")),
]
