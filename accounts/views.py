from django.contrib import messages
from django.contrib.auth import login
from django.shortcuts import redirect, render

from .forms import RegisterForm


def register(request):
    """Registration. GET shows the form, POST creates the user and logs him in."""
    if request.user.is_authenticated:
        return redirect("shop:home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()          # the password is saved hashed, not as plain text
            login(request, user)        # log in right after registration
            messages.success(request, f"Welcome, {user.username}! Your account was created.")
            return redirect("shop:home")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})
