"""
Views of the shop.

Rule of every form view below:
    GET  request -> show an empty (or filled) form
    POST request -> take the data the user sent, validate it, save it
"""

from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BouquetForm, CategoryForm, OrderForm, OrderItemForm
from .models import Bouquet, Category, Order, OrderItem

BOUQUETS_PER_PAGE = 6


def paginate(request, queryset, per_page):
    """Django Pagination: returns only the objects of the current page."""
    paginator = Paginator(queryset, per_page)
    page_number = request.GET.get("page")      # ?page=2
    return paginator.get_page(page_number)


# =================================================================
# Home page
# =================================================================
def home(request):
    latest = Bouquet.objects.filter(is_available=True).select_related("category")[:3]
    categories = Category.objects.annotate(bouquet_count=Count("bouquets"))
    return render(request, "shop/home.html", {"latest": latest, "categories": categories})


# =================================================================
# BOUQUET  - everyone can read, only staff can create / update / delete
# =================================================================
def bouquet_list(request):
    """READ (list). Uses GET parameters for search and filter:
    /bouquets/?q=rose&category=2&page=2"""
    bouquets = Bouquet.objects.select_related("category")

    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "")

    if query:
        bouquets = bouquets.filter(Q(name__icontains=query) | Q(description__icontains=query))
    if category_id.isdigit():
        bouquets = bouquets.filter(category_id=category_id)

    page_obj = paginate(request, bouquets, BOUQUETS_PER_PAGE)
    context = {
        "page_obj": page_obj,
        "categories": Category.objects.all(),
        "query": query,
        "selected_category": category_id,
    }
    return render(request, "shop/bouquet_list.html", context)


def bouquet_detail(request, pk):
    """READ (one object)."""
    bouquet = get_object_or_404(Bouquet.objects.select_related("category"), pk=pk)
    return render(request, "shop/bouquet_detail.html", {"bouquet": bouquet})


@staff_member_required
def bouquet_create(request):
    """CREATE."""
    if request.method == "POST":
        # request.FILES is needed for the image upload
        form = BouquetForm(request.POST, request.FILES)
        if form.is_valid():
            bouquet = form.save()
            messages.success(request, f"Bouquet \"{bouquet}\" was created.")
            return redirect(bouquet)
    else:
        form = BouquetForm()
    return render(request, "shop/form.html", {"form": form, "title": "New bouquet"})


@staff_member_required
def bouquet_update(request, pk):
    """UPDATE."""
    bouquet = get_object_or_404(Bouquet, pk=pk)
    if request.method == "POST":
        form = BouquetForm(request.POST, request.FILES, instance=bouquet)
        if form.is_valid():
            form.save()
            messages.success(request, "Bouquet was updated.")
            return redirect(bouquet)
    else:
        form = BouquetForm(instance=bouquet)
    return render(request, "shop/form.html", {"form": form, "title": f"Edit: {bouquet}"})


@staff_member_required
def bouquet_delete(request, pk):
    """DELETE. GET shows a confirmation page, POST really deletes."""
    bouquet = get_object_or_404(Bouquet, pk=pk)
    if request.method == "POST":
        if bouquet.order_items.exists():
            messages.error(request, "This bouquet is in orders, so it cannot be deleted. "
                                    "Mark it as not available instead.")
            return redirect(bouquet)
        bouquet.delete()
        messages.success(request, "Bouquet was deleted.")
        return redirect("shop:bouquet_list")
    return render(request, "shop/confirm_delete.html",
                  {"object": bouquet, "cancel_url": bouquet.get_absolute_url()})


# =================================================================
# CATEGORY - everyone can read, only staff can create / update / delete
# =================================================================
def category_list(request):
    categories = Category.objects.annotate(bouquet_count=Count("bouquets"))
    return render(request, "shop/category_list.html", {"categories": categories})


def category_detail(request, pk):
    category = get_object_or_404(Category, pk=pk)
    page_obj = paginate(request, category.bouquets.select_related("category"), BOUQUETS_PER_PAGE)
    return render(request, "shop/category_detail.html",
                  {"category": category, "page_obj": page_obj})


@staff_member_required
def category_create(request):
    if request.method == "POST":
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, f"Category \"{category}\" was created.")
            return redirect(category)
    else:
        form = CategoryForm()
    return render(request, "shop/form.html", {"form": form, "title": "New category"})


@staff_member_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, "Category was updated.")
            return redirect(category)
    else:
        form = CategoryForm(instance=category)
    return render(request, "shop/form.html", {"form": form, "title": f"Edit: {category}"})


@staff_member_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    if request.method == "POST":
        if OrderItem.objects.filter(bouquet__category=category).exists():
            messages.error(request, "Bouquets of this category are in orders, "
                                    "so the category cannot be deleted.")
            return redirect(category)
        category.delete()
        messages.success(request, "Category was deleted.")
        return redirect("shop:category_list")
    return render(request, "shop/confirm_delete.html", {
        "object": category,
        "cancel_url": category.get_absolute_url(),
        "warning": "All bouquets of this category will be deleted too.",
    })


# =================================================================
# ORDER - only logged-in users; a user sees only HIS OWN orders
# =================================================================
def get_user_order(request, pk):
    """Staff can open any order, a customer only his own (others get 404)."""
    orders = Order.objects.all() if request.user.is_staff else request.user.orders.all()
    return get_object_or_404(orders, pk=pk)


@login_required
def order_list(request):
    orders = Order.objects.select_related("customer").prefetch_related("items")
    if not request.user.is_staff:
        orders = orders.filter(customer=request.user)
    page_obj = paginate(request, orders, 10)
    return render(request, "shop/order_list.html", {"page_obj": page_obj})


@login_required
def order_detail(request, pk):
    order = get_user_order(request, pk)
    items = order.items.select_related("bouquet")
    return render(request, "shop/order_detail.html", {
        "order": order,
        "items": items,
        "item_form": OrderItemForm(),
    })


@login_required
def order_create(request):
    # ?bouquet=5 -> after creating the order this bouquet is added to it
    bouquet_id = request.GET.get("bouquet") or request.POST.get("bouquet")

    if request.method == "POST":
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.customer = request.user          # the owner is the logged-in user
            order.save()
            if bouquet_id and bouquet_id.isdigit():
                bouquet = Bouquet.objects.filter(pk=bouquet_id, is_available=True).first()
                if bouquet and bouquet.stock > 0:
                    OrderItem.objects.create(order=order, bouquet=bouquet,
                                             quantity=1, price=bouquet.price)
            messages.success(request, f"Order #{order.pk} was created. Now add bouquets to it.")
            return redirect(order)
    else:
        form = OrderForm()
    return render(request, "shop/form.html", {
        "form": form,
        "title": "New order",
        "hidden_bouquet": bouquet_id,
    })


@login_required
def order_update(request, pk):
    order = get_user_order(request, pk)
    if not order.is_editable and not request.user.is_staff:
        messages.error(request, "Only new orders can be changed.")
        return redirect(order)
    if request.method == "POST":
        form = OrderForm(request.POST, instance=order)
        if form.is_valid():
            form.save()
            messages.success(request, "Order was updated.")
            return redirect(order)
    else:
        form = OrderForm(instance=order)
    return render(request, "shop/form.html", {"form": form, "title": f"Edit order #{order.pk}"})


@login_required
def order_delete(request, pk):
    order = get_user_order(request, pk)
    if not order.is_editable and not request.user.is_staff:
        messages.error(request, "Only new orders can be deleted.")
        return redirect(order)
    if request.method == "POST":
        order.delete()
        messages.success(request, "Order was deleted.")
        return redirect("shop:order_list")
    return render(request, "shop/confirm_delete.html",
                  {"object": order, "cancel_url": order.get_absolute_url()})


# =================================================================
# ORDER ITEM - lines of an order (create / update / delete)
# =================================================================
@login_required
def order_item_add(request, order_pk):
    """CREATE an order line. Only POST is accepted."""
    order = get_user_order(request, order_pk)
    if request.method != "POST" or not order.is_editable:
        return redirect(order)

    form = OrderItemForm(request.POST)
    if form.is_valid():
        bouquet = form.cleaned_data["bouquet"]
        quantity = form.cleaned_data["quantity"]
        item = order.items.filter(bouquet=bouquet).first()
        if item:                                   # already in the order -> add quantity
            if item.quantity + quantity > bouquet.stock:
                messages.error(request, f"Only {bouquet.stock} pcs of \"{bouquet}\" in stock.")
                return redirect(order)
            item.quantity += quantity
            item.save()
        else:
            OrderItem.objects.create(order=order, bouquet=bouquet,
                                     quantity=quantity, price=bouquet.price)
        messages.success(request, f"\"{bouquet}\" was added to the order.")
    else:
        for error in form.non_field_errors():
            messages.error(request, error)
    return redirect(order)


@login_required
def order_item_update(request, pk):
    """UPDATE the quantity of an order line."""
    item = get_object_or_404(OrderItem, pk=pk)
    order = get_user_order(request, item.order_id)
    if not order.is_editable:
        return redirect(order)

    if request.method == "POST":
        form = OrderItemForm(request.POST, instance=item, order=order)
        if form.is_valid():
            item = form.save(commit=False)
            item.price = item.bouquet.price
            item.save()
            messages.success(request, "Order line was updated.")
            return redirect(order)
    else:
        form = OrderItemForm(instance=item, order=order)
    return render(request, "shop/form.html",
                  {"form": form, "title": f"Edit line in order #{order.pk}"})


@login_required
def order_item_delete(request, pk):
    """DELETE an order line. Only POST is accepted."""
    item = get_object_or_404(OrderItem, pk=pk)
    order = get_user_order(request, item.order_id)
    if request.method == "POST" and order.is_editable:
        item.delete()
        messages.success(request, "Bouquet was removed from the order.")
    return redirect(order)
