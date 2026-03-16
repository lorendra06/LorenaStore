"""
URL configuration for the main application.

Maps URL patterns to their corresponding view functions or class-based
views. Routes are grouped by feature area:

    - Home
    - Authentication (login, logout, register, password reset)
    - Store Management (CRUD operations on stores)
    - Product Management (CRUD operations on products)
    - Shopping Cart (view, add, remove, clear)
    - Orders (list, create, checkout)
    - Reviews (add, delete)
    - REST API (JSON endpoints for stores, products, reviews)
"""

from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Home — lists all available products
    path("", views.all_products, name="home"),
    # --- Authentication ---
    path("login/", views.custom_login, name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
    # Allows users to recover their forgotten username via email
    path(
        "forgot-username/",
        views.forgot_username,
        name="forgot_username",
    ),
    # Password Reset — four-step Django flow:
    # 1) User submits their email address
    path(
        "reset-password/",
        views.CustomPasswordResetView.as_view(),
        name="password_reset",
    ),
    # 2) Confirmation that the reset email has been sent
    path(
        "reset-password-sent/",
        views.CustomPasswordResetDoneView.as_view(),
        name="password_reset_done",
    ),
    # 3) User clicks the link in the email and sets a new password
    path(
        "reset-password-confirm/<uidb64>/<token>/",
        views.CustomPasswordResetConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    # 4) Success page shown after the password has been reset
    path(
        "reset-password-complete/",
        views.CustomPasswordResetCompleteView.as_view(),
        name="password_reset_complete",
    ),
    # --- Store Management ---
    # List all stores
    path("stores/", views.store_list, name="store_list"),
    # Create a new store (merchants only)
    path("stores/create/", views.create_store, name="create_store"),
    # View all stores belonging to a specific owner
    path(
        "stores/owner/<int:owner_id>/",
        views.store_detail_by_owner,
        name="store_detail_by_owner",
    ),
    # Update a store identified by its primary key
    path(
        "stores/<int:store_id>/update/",
        views.update_store_by_id,
        name="update_store",
    ),
    # Delete a store identified by its primary key
    path(
        "stores/<int:store_id>/delete/",
        views.delete_store_by_id,
        name="delete_store",
    ),
    # --- Product Management ---
    # List every product across all stores
    path("products/", views.all_products, name="all_products"),
    # List all products within a specific store
    path(
        "stores/<int:store_id>/products/",
        views.product_list,
        name="product_list",
    ),
    # Add a new product to a specific store
    path(
        "stores/<int:store_id>/products/add/",
        views.product_create,
        name="product_create",
    ),
    # View details of a single product within a store
    path(
        "stores/<int:store_id>/products/<int:product_id>/",
        views.product_detail_by_store,
        name="product_detail",
    ),
    # Update a product by its primary key
    path(
        "products/<int:product_id>/update/",
        views.product_update_by_store_and_id,
        name="product_update",
    ),
    # Delete a product by its primary key
    path(
        "products/<int:product_id>/delete/",
        views.product_delete_by_store_and_id,
        name="product_delete",
    ),
    # --- Shopping Cart ---
    # Display the current user's cart
    path("cart/", views.shopping_cart, name="shopping_cart"),
    # Add a product to the cart
    path(
        "cart/add/<int:product_id>/",
        views.add_to_cart,
        name="add_to_cart",
    ),
    # Remove a single product from the cart
    path(
        "cart/remove/<int:product_id>/",
        views.del_product_from_cart,
        name="del_product_from_cart",
    ),
    # Remove all items from the cart at once
    path("cart/clear/", views.clear_cart, name="clear_cart"),
    # --- Orders ---
    # List all orders placed by the current user
    path("orders/", views.order_list, name="order_list"),
    # Create a direct order for a specific product (buy now)
    path(
        "stores/<int:store_id>/products/<int:product_id>/order/",
        views.order_create,
        name="order_create",
    ),
    # Convert the current cart into a confirmed order
    path("checkout/", views.checkout, name="checkout"),
    # --- Reviews ---
    # Submit a review for a specific product
    path(
        "stores/<int:store_id>/products/<int:product_id>/review/",
        views.add_review,
        name="add_review",
    ),
    # Delete a review by its primary key
    path(
        "reviews/<int:review_id>/delete/",
        views.delete_review,
        name="delete_review",
    ),
    # --- REST API -------------------------------------------
    # Welcome / health-check endpoint for the API
    path(
        "api/",
        views.api_welcome,
        name="api_welcome",
    ),
    # Stores — list all stores or create a new one
    path(
        "api/stores/",
        views.api_store_list,
        name="api_store_list",
    ),
    # Stores — list all stores belonging to a specific vendor
    path(
        "api/vendors/<int:owner_id>/stores/",
        views.api_vendor_stores,
        name="api_vendor_stores",
    ),
    # Products — list all products in a store or create a new one
    path(
        "api/stores/<int:store_id>/products/",
        views.api_store_products,
        name="api_store_products",
    ),
    # Products — retrieve, update, or delete a single product
    path(
        "api/stores/<int:store_id>/products/<int:product_id>/",
        views.api_product_detail,
        name="api_product_detail",
    ),
    # Reviews — list all reviews for a specific product
    path(
        "api/stores/<int:store_id>/products/<int:product_id>/reviews/",
        views.api_product_reviews,
        name="api_product_reviews",
    ),
]
