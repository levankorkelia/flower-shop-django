from django import forms
from django.utils import timezone

from .models import Bouquet, Category, Order, OrderItem


class BootstrapFormMixin:
    """Adds Bootstrap CSS classes to every field of a form."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs["class"] = "form-check-input"
            elif isinstance(field.widget, forms.Select):
                field.widget.attrs["class"] = "form-select"
            else:
                field.widget.attrs["class"] = "form-control"


class CategoryForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name", "description"]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}


class BouquetForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Bouquet
        fields = ["category", "name", "description", "price", "stock", "is_available", "image"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class OrderForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = ["address", "phone", "delivery_date", "note"]
        widgets = {
            "delivery_date": forms.DateInput(attrs={"type": "date"}),
            "note": forms.Textarea(attrs={"rows": 3}),
        }

    def clean_delivery_date(self):
        date = self.cleaned_data["delivery_date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Delivery date cannot be in the past.")
        return date


class OrderItemForm(BootstrapFormMixin, forms.ModelForm):
    class Meta:
        model = OrderItem
        fields = ["bouquet", "quantity"]

    def __init__(self, *args, order=None, **kwargs):
        super().__init__(*args, **kwargs)
        # When editing a line, we know its order (used for the duplicate check)
        self.order = order
        # Only bouquets that can be bought are shown in the list
        self.fields["bouquet"].queryset = Bouquet.objects.filter(is_available=True)
        self.fields["quantity"].widget.attrs["min"] = 1

    def clean(self):
        cleaned = super().clean()
        bouquet = cleaned.get("bouquet")
        quantity = cleaned.get("quantity")
        if bouquet and quantity and quantity > bouquet.stock:
            raise forms.ValidationError(f"Only {bouquet.stock} pcs of \"{bouquet}\" in stock.")
        if self.order and bouquet:
            duplicate = self.order.items.filter(bouquet=bouquet).exclude(pk=self.instance.pk)
            if duplicate.exists():
                raise forms.ValidationError(f"\"{bouquet}\" is already in this order. "
                                            "Change the quantity of that line instead.")
        return cleaned
