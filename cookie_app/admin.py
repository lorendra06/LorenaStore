"""
Django admin configuration for the main application.

Each model is registered with a dedicated ModelAdmin class that
controls how records are displayed, filtered, and searched in the
Django admin interface.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    User,
    Store,
    Product,
    Order,
    OrderItem,
    Review,
    Cart,
    CartItem,
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    """
    Admin configuration for the custom User model.

    Extends Django's built-in UserAdmin to surface the `is_merchant`
    flag in both the list view and the add/edit fieldsets, so admins
    can easily identify and manage merchant accounts.
    """

    # Show merchant and permission status at a glance in the list
    list_display = (
        "username",
        "email",
        "is_merchant",
        "is_staff",
        "is_superuser",
        "date_joined",
    )
    # Sidebar filters for quick segmentation by role and status
    list_filter = (
        "is_merchant",
        "is_staff",
        "is_superuser",
        "is_active",
    )
    # Append the custom Role section to the default UserAdmin fieldsets
    fieldsets = UserAdmin.fieldsets + (("Role", {"fields": ("is_merchant",)}),)
    # Also expose is_merchant when creating a new user via the admin
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Role", {"fields": ("is_merchant",)}),
    )


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Store model.

    Displays the store name and its owner, with filtering by owner
    and full-text search across store names and owner usernames.
    """

    list_display = ("name", "owner")
    # Allow filtering the store list by owner in the sidebar
    list_filter = ("owner",)
    # Support searching by store name or the owner's username
    search_fields = ("name", "owner__username")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Product model.

    Shows the product name, price, and the store it belongs to.
    Supports filtering by store and searching by product name.
    """

    list_display = ("name", "price", "store")
    # Allow filtering the product list by store in the sidebar
    list_filter = ("store",)
    search_fields = ("name",)


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Order model.

    Displays order ID, customer, total price, and creation timestamp.
    Supports filtering by date and searching by customer username.
    """

    list_display = ("id", "customer", "total_price", "created_at")
    # Allow filtering orders by the date they were placed
    list_filter = ("created_at",)
    # Support searching by the username of the customer
    search_fields = ("customer__username",)


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """
    Admin configuration for the OrderItem model.

    Shows the parent order, the product, the quantity ordered, and
    the price captured at the time of purchase.
    """

    list_display = ("order", "product", "quantity", "price")


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Cart model.

    Displays the customer who owns the cart. Each user has at most
    one cart (OneToOne), so the customer column is the main identifier.
    """

    list_display = ("customer",)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    """
    Admin configuration for the CartItem model.

    Shows the parent cart, the product added, and the quantity.
    Useful for inspecting individual line items inside a cart.
    """

    list_display = ("cart", "product", "quantity")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """
    Admin configuration for the Review model.

    Displays the reviewed product, the customer who wrote the review,
    and the numeric rating. Admins can use this to moderate content
    or manually toggle the verified flag on a review.
    """

    list_display = ("product", "customer", "rating")
