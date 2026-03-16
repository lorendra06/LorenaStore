"""
Views for the cookie_app.
Handles user authentication, password resets,
and store/product management.
"""

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login as auth_login
from django.contrib.auth import views as auth_views
from django.contrib.auth import authenticate
from django.contrib.auth import login as auth_login_view
from django.urls import reverse_lazy
from django.contrib import messages
from django.core.mail import send_mail
from django.http import Http404
from django.db import transaction

from .forms import RegisterForm
from .models import (
    User,
    Product,
    Store,
    Order,
    Review,
    OrderItem,
)

# ──────────────────────────────────────────────
#  REST API VIEWS
# ──────────────────────────────────────────────
from .serializers import (
    StoreSerializer,
    ProductSerializer,
    ReviewSerializer,
)
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from rest_framework.response import Response

# --- Custom Login ---


def custom_login(request):
    """Login view that redirects superusers to /admin/ and others to home."""
    if request.user.is_authenticated:
        if request.user.is_superuser:
            return redirect("/admin/")
        return redirect("home")

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login_view(request, user)
            if user.is_superuser:
                return redirect("/admin/")
            if user.is_merchant:
                return redirect("store_list")
            return redirect("home")
        else:
            return render(
                request,
                "users/login.html",
                {"error": "Invalid username or password."},
            )

    return render(request, "users/login.html")


# --- Password Reset Flow ---


class CustomPasswordResetView(auth_views.PasswordResetView):
    """
    Sends a password reset email with a secure token link.
    Token expires after PASSWORD_RESET_TIMEOUT seconds (1 hour).
    """

    template_name = "users/password_reset.html"
    email_template_name = "users/password_reset_email.html"
    subject_template_name = "users/password_reset_subject.txt"
    success_url = reverse_lazy("password_reset_done")


class CustomPasswordResetDoneView(auth_views.PasswordResetDoneView):
    """Confirms the reset email has been sent."""

    template_name = "users/password_reset_done.html"


class CustomPasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    """
    Validates the unique token sent via email
    before allowing the user to update their credentials.
    """

    template_name = "users/password_reset_confirm.html"
    success_url = reverse_lazy("password_reset_complete")


class CustomPasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    """
    Notifies the user that the password change was successful
    and provides a link to log in.
    """

    template_name = "users/password_reset_complete.html"


# --- Username Recovery ---


def forgot_username(request):
    """Sends the username to the user's email address."""
    if request.method == "POST":
        email = request.POST.get("email")
        user = User.objects.filter(email=email).first()

        if user:
            subject = "Your Lorena Store Username Recovery"
            message = (
                "Hello,\n\n"
                "You requested a reminder of your username.\n"
                "Your username is: " + user.username + "\n\n"
                "Best regards,\nLorena Store Team"
            )
            send_mail(subject, message, "noreply@lorenastore.com", [email])

        messages.success(
            request,
            "If an account exists with this email, "
            "the username has been sent. "
            "Please check your inbox.",
        )
        return redirect("login")

    return render(
        request,
        "users/forgot_username.html",
        {"page_title": "Forgot Username"},
    )


def register(request):
    """Handles user registration with role selection (buyer or merchant)."""
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            role = request.POST.get("role", "buyer")
            user.is_merchant = role == "merchant"
            user.save()
            auth_login(request, user)
            if user.is_merchant:
                return redirect("create_store")
            return redirect("store_list")
    else:
        form = RegisterForm()
    return render(request, "users/register.html", {"form": form})


# --- Store Management ---


@login_required
def create_store(request):
    """View to handle the creation of a new store."""
    # Only merchants can create stores
    if not request.user.is_merchant:
        messages.error(request, "Only merchants can create stores.")
        return redirect("home")

    if request.method == "POST":
        name = request.POST.get("name")
        if name:
            Store.objects.create(name=name, owner=request.user)
            return redirect("store_list")
    return render(
        request,
        "stores/store_form.html",
        {"page_title": "Create Store"},
    )


@login_required
def store_list(request):
    """Merchants see their own stores. Buyers are redirected to products."""
    if not request.user.is_merchant:
        return redirect("all_products")
    stores = Store.objects.filter(owner=request.user)
    return render(
        request,
        "stores/store_list.html",
        {"stores": stores, "page_title": "My Stores"},
    )


@login_required
def store_detail_by_owner(request, owner_id):
    """View to display all stores belonging to a specific owner."""
    # Only allow the owner to view their own stores page
    if request.user.id != owner_id:
        messages.error(
            request,
            "You do not have permission to view this page.",
        )
        return redirect("home")

    stores = Store.objects.filter(owner__id=owner_id)

    if not stores.exists():
        raise Http404("No Stores match the given query.")

    return render(
        request,
        "stores/store_detail.html",
        {"stores": stores, "page_title": "My Stores"},
    )


@login_required
def update_store_by_id(request, store_id):
    """View to handle the update of a specific store by its ID."""
    # Only the merchant who owns this store can edit it
    if not request.user.is_merchant:
        messages.error(request, "Only merchants can edit stores.")
        return redirect("home")

    store = get_object_or_404(Store, id=store_id, owner=request.user)

    if request.method == "POST":
        name = request.POST.get("name")
        if name:
            store.name = name
            store.save()
            messages.success(request, "Store updated successfully!")
            return redirect("store_detail_by_owner", owner_id=store.owner.id)

    return render(
        request,
        "stores/store_form.html",
        {"store": store, "page_title": f"Edit Store: {store.name}"},
    )


@login_required
def delete_store_by_id(request, store_id):
    """View to handle the deletion of a specific store by its ID."""
    # Only the merchant who owns this store can delete it
    if not request.user.is_merchant:
        messages.error(request, "Only merchants can delete stores.")
        return redirect("home")

    store = get_object_or_404(Store, id=store_id, owner=request.user)

    if request.method == "POST":
        store.delete()
        messages.success(request, "Store deleted successfully!")
        return redirect("store_list")

    return render(
        request,
        "stores/store_delete_confirm.html",
        {"store": store, "page_title": f"Delete Store: {store.name}"},
    )


# --- Product Management ---


@login_required
def product_create(request, store_id):
    """View to handle the creation of a new product within a store."""
    # Only the merchant who owns this store can add products
    if not request.user.is_merchant:
        messages.error(request, "Only merchants can add products.")
        return redirect("home")

    store = get_object_or_404(Store, id=store_id, owner=request.user)
    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        if name and price:
            Product.objects.create(name=name, price=price, store=store)
            return redirect("product_list", store_id=store.id)
    return render(
        request,
        "products/product_form.html",
        {"store": store, "page_title": f"Add Product to {store.name}"},
    )


@login_required
def all_products(request):
    """View to display all products across all stores."""
    products = Product.objects.all()
    return render(
        request,
        "products/all_products.html",
        {"products": products, "page_title": "All Products"},
    )


@login_required
def product_list(request, store_id):
    """View to display all products for a specific store."""
    store = get_object_or_404(Store, id=store_id)
    products = store.products.all()
    return render(
        request,
        "products/product_list.html",
        {
            "store": store,
            "products": products,
            "page_title": f"Products in {store.name}",
        },
    )


@login_required
def product_detail_by_store(request, store_id, product_id):
    """View to display the details of a specific product within a store."""
    store = get_object_or_404(Store, id=store_id)
    product = get_object_or_404(Product, id=product_id, store=store)

    user_has_reviewed = (
        Review.objects.filter(product=product, customer=request.user).exists()
        if request.user.is_authenticated
        else False
    )

    user_has_purchased = (
        OrderItem.objects.filter(
            order__customer=request.user,
            product=product,
        ).exists()
        if request.user.is_authenticated
        else False
    )

    return render(
        request,
        "products/product_detail.html",
        {
            "product": product,
            "store": store,
            "user_has_reviewed": user_has_reviewed,
            "user_has_purchased": user_has_purchased,
            "page_title": f"Product Details: {product.name}",
        },
    )


@login_required
def product_update_by_store_and_id(request, product_id):
    """View to handle the update of an existing product within a store."""
    # Only the merchant who owns the store can edit its products
    if not request.user.is_merchant:
        messages.error(request, "Only merchants can edit products.")
        return redirect("home")

    product = get_object_or_404(
        Product,
        id=product_id,
        store__owner=request.user,
    )

    if request.method == "POST":
        name = request.POST.get("name")
        price = request.POST.get("price")
        if name and price:
            product.name = name
            product.price = price
            product.save()
            messages.success(request, "Product updated successfully!")
            return redirect(
                "product_detail",
                store_id=product.store.id,
                product_id=product.id,
            )

    return render(
        request,
        "products/product_form.html",
        {
            "product": product,
            "page_title": f"Edit Product: {product.name}",
        },
    )


@login_required
def product_delete_by_store_and_id(request, product_id):
    """View to handle the deletion of an existing product within a store."""
    # Only the merchant who owns the store can delete its products
    if not request.user.is_merchant:
        messages.error(request, "Only merchants can delete products.")
        return redirect("home")

    product = get_object_or_404(
        Product,
        id=product_id,
        store__owner=request.user,
    )

    if request.method == "POST":
        product.delete()
        messages.success(request, "Product deleted successfully!")
        return redirect("product_list", store_id=product.store.id)

    return render(
        request,
        "products/product_delete_confirm.html",
        {"product": product, "page_title": f"Delete Product: {product.name}"},
    )


# --- Orders ---


@login_required
def order_list(request):
    """View to display all orders for the logged-in customer."""
    # Only buyers have orders
    if request.user.is_merchant:
        messages.error(request, "Merchants do not have orders.")
        return redirect("store_list")

    orders = request.user.orders.all()

    # Summarize order items - group duplicate products per order
    orders_with_items = []
    for order in orders:
        try:
            items = order.items.all()

            # Group by product, summing quantities and subtotals
            summarized = {}
            for item in items:
                pid = item.product.id
                if pid in summarized:
                    summarized[pid]["quantity"] += item.quantity
                    summarized[pid]["subtotal"] += item.price * item.quantity
                else:
                    summarized[pid] = {
                        "product": item.product,
                        "quantity": item.quantity,
                        "price": item.price,
                        "subtotal": item.price * item.quantity,
                    }

            orders_with_items.append(
                {
                    "order": order,
                    "items": list(summarized.values()),
                }
            )
        except Exception:
            # Skip orders with corrupted data
            orders_with_items.append(
                {
                    "order": order,
                    "items": [],
                }
            )

    return render(
        request,
        "orders/order_list.html",
        {
            "orders_with_items": orders_with_items,
            "page_title": "My Orders",
        },
    )


@login_required
def order_create(request, product_id, store_id):
    """Buy Now - adds product to session cart then redirects to checkout."""
    # Only buyers can place orders
    if request.user.is_merchant:
        messages.error(request, "Merchants cannot place orders.")
        return redirect("store_list")

    product = get_object_or_404(Product, id=product_id, store__id=store_id)

    if request.method == "POST":
        quantity = int(request.POST.get("quantity", 1))
        if quantity < 1:
            quantity = 1

        # Add directly to session cart then go to checkout
        cart = request.session.get("cart", {})
        key = str(product_id)

        if key in cart:
            cart[key]["quantity"] += quantity
        else:
            cart[key] = {
                "name": product.name,
                "price": str(product.price),
                "quantity": quantity,
            }

        request.session["cart"] = cart
        request.session.modified = True

        return redirect("checkout")

    # GET - show quantity selector
    return render(
        request,
        "orders/order_form.html",
        {
            "product": product,
            "page_title": f"Buy {product.name}",
        },
    )


@login_required
def checkout(request):
    """Handles checkout using the session cart."""
    cart = request.session.get("cart", {})

    if not cart:
        messages.warning(request, "Your cart is empty.")
        return redirect("shopping_cart")

    # Build cart items list from session + DB
    cart_items = []
    for product_id, item_data in cart.items():
        product = Product.objects.filter(id=int(product_id)).first()
        if product:
            cart_items.append(
                {
                    "product": product,
                    "quantity": item_data["quantity"],
                    "subtotal": product.price * item_data["quantity"],
                }
            )

    if request.method == "POST":
        try:
            with transaction.atomic():
                grand_total = sum(item["subtotal"] for item in cart_items)
                order = Order.objects.create(
                    customer=request.user,
                    total_price=grand_total,
                )

                invoice_lines = []
                for item in cart_items:
                    OrderItem.objects.create(
                        order=order,
                        product=item["product"],
                        quantity=item["quantity"],
                        price=item["product"].price,
                    )
                    subtotal = item["subtotal"]
                    line = (
                        "  - "
                        + item["product"].name
                        + " x"
                        + str(item["quantity"])
                        + " @ $"
                        + str(item["product"].price)
                        + " = $"
                        + str(subtotal)
                    )
                    invoice_lines.append(line)

        except Exception:
            err_msg = "Order failed. Please try again."
            messages.error(request, err_msg)
            return redirect("shopping_cart")

        # Clear session cart after successful order
        request.session["cart"] = {}
        request.session.modified = True

        if request.user.email:
            sep = "-" * 40
            body_parts = [
                "Hello " + request.user.username + ",",
                "",
                "Thank you for your order! Here is your invoice:",
                "",
                "Order #" + str(order.id),
                sep,
            ]
            body_parts.extend(invoice_lines)
            body_parts.extend(
                [
                    sep,
                    "TOTAL: $" + str(grand_total),
                    "",
                    "We appreciate your business!",
                    "",
                    "Best regards,",
                    "Lorena Store Team",
                ]
            )
            message = "\n".join(body_parts)
            subject = f"Lorena Store - Order #{order.id} Confirmation"
            send_mail(
                subject,
                message,
                "noreply@lorenastore.com",
                [request.user.email],
                fail_silently=True,
            )

        ok_msg = "Order placed! Invoice sent to your email."
        messages.success(request, ok_msg)
        return redirect("order_list")

    grand_total = sum(item["subtotal"] for item in cart_items)
    return render(
        request,
        "orders/checkout.html",
        {
            "cart_items": cart_items,
            "grand_total": grand_total,
            "page_title": "Checkout",
        },
    )


@login_required
def shopping_cart(request):
    """View to display the shopping cart stored in the session."""
    # Only buyers have a cart
    if request.user.is_merchant:
        messages.error(request, "Merchants do not have a cart.")
        return redirect("store_list")

    # Get cart from session: {product_id: {name, price, quantity}}
    cart = request.session.get("cart", {})

    # Build a list of cart items with product objects for the template
    cart_items = []
    for product_id, item_data in cart.items():
        product = Product.objects.filter(id=int(product_id)).first()
        if product:
            cart_items.append(
                {
                    "product": product,
                    "quantity": item_data["quantity"],
                    "subtotal": product.price * item_data["quantity"],
                }
            )

    return render(
        request,
        "cart/cart.html",
        {"cart_items": cart_items, "page_title": "My Shopping Cart"},
    )


@login_required
def add_to_cart(request, product_id):
    """View to add a product to the session-based cart."""
    # Only buyers can add to cart
    if request.user.is_merchant:
        messages.error(request, "Merchants cannot add products to cart.")
        return redirect("store_list")

    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        quantity = int(request.POST.get("quantity", 1))
        if quantity < 1:
            quantity = 1

        # Get or initialize cart from session
        cart = request.session.get("cart", {})
        key = str(product_id)

        if key in cart:
            cart[key]["quantity"] += quantity
        else:
            cart[key] = {
                "name": product.name,
                "price": str(product.price),
                "quantity": quantity,
            }

        # Save cart back to session
        request.session["cart"] = cart
        request.session.modified = True
        messages.success(
            request,
            f"{quantity} x {product.name} added to cart.",
        )
        return redirect("shopping_cart")

    # GET - show quantity selector form
    return render(
        request,
        "cart/add_to_cart.html",
        {
            "product": product,
            "page_title": f"Add {product.name} to Cart",
        },
    )


@login_required
def del_product_from_cart(request, product_id):
    """View to handle removal of a product from the session cart."""
    # Only buyers can remove products from cart
    if request.user.is_merchant:
        messages.error(request, "Merchants do not have a cart.")
        return redirect("store_list")

    key = str(product_id)
    cart = request.session.get("cart", {})
    product = get_object_or_404(Product, id=product_id)

    if request.method == "POST":
        if key in cart:
            del cart[key]
            request.session["cart"] = cart
            request.session.modified = True
            messages.success(
                request,
                "Product removed from cart successfully!",
            )
        return redirect("shopping_cart")

    return render(
        request,
        "cart/cart_item_delete_confirm.html",
        {
            "product": product,
            "page_title": f"Remove {product.name} from Cart",
        },
    )


@login_required
def clear_cart(request):
    """View to remove all products from the session cart."""
    # Only buyers have a cart
    if request.user.is_merchant:
        messages.error(request, "Merchants do not have a cart.")
        return redirect("store_list")

    if request.method == "POST":
        request.session["cart"] = {}
        request.session.modified = True
        messages.success(request, "Your cart has been cleared.")
        return redirect("shopping_cart")

    return render(
        request,
        "cart/cart_clear_confirm.html",
        {"page_title": "Clear Cart"},
    )


# --- Reviews ---


@login_required
def add_review(request, store_id, product_id):
    """Buyers can leave a review on a product.
    Verified if they purchased it."""
    if request.user.is_merchant:
        messages.error(request, "Only buyers can leave reviews.")
        return redirect(
            "product_detail",
            store_id=store_id,
            product_id=product_id,
        )

    product = get_object_or_404(Product, id=product_id, store__id=store_id)

    # Check if buyer already reviewed this product
    existing = Review.objects.filter(
        product=product,
        customer=request.user,
    ).first()
    if existing:
        messages.warning(request, "You have already reviewed this product.")
        return redirect(
            "product_detail",
            store_id=store_id,
            product_id=product_id,
        )

    # Check if buyer has purchased this product (verified review)
    has_purchased = OrderItem.objects.filter(
        order__customer=request.user,
        product=product,
    ).exists()

    if request.method == "POST":
        rating = request.POST.get("rating")
        comment = request.POST.get("comment", "").strip()
        if not rating or not comment:
            messages.error(
                request,
                "Please provide both a rating and a comment.",
            )
        else:
            try:
                Review.objects.create(
                    product=product,
                    customer=request.user,
                    rating=int(rating),
                    comment=comment,
                    verified=has_purchased,
                )
                messages.success(request, "Review added successfully!")
            except Exception:
                messages.error(
                    request,
                    "An error occurred while submitting your "
                    "review. Please try again.",
                )
        return redirect(
            "product_detail",
            store_id=store_id,
            product_id=product_id,
        )

    return render(
        request,
        "products/add_review.html",
        {
            "product": product,
            "has_purchased": has_purchased,
            "page_title": "Review " + product.name,
        },
    )


@login_required
def delete_review(request, review_id):
    """Buyers can delete their own reviews."""
    review = get_object_or_404(Review, id=review_id, customer=request.user)
    store_id = review.product.store.id
    product_id = review.product.id

    if request.method == "POST":
        review.delete()
        messages.success(request, "Review deleted.")

    return redirect(
        "product_detail",
        store_id=store_id,
        product_id=product_id,
    )


# --- Welcome endpoint ---


@api_view(["GET"])
def api_welcome(request):
    """Welcome endpoint — confirms the API is running."""
    return Response(
        {"message": "Welcome to the Lorena Store API!"},
        status=status.HTTP_200_OK,
    )


# --- Store endpoints ---


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def api_store_list(request):
    """
    GET  /api/stores/  — list all stores (buyers and merchants).
    POST /api/stores/  — create a new store (merchants only).
    """
    if request.method == "GET":
        stores = Store.objects.all()
        serializer = StoreSerializer(stores, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # POST — only merchants can create stores
    if not request.user.is_merchant:
        return Response(
            {"error": "Only merchants can create stores."},
            status=status.HTTP_403_FORBIDDEN,
        )

    serializer = StoreSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(owner=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def api_vendor_stores(request, owner_id):
    """
    GET /api/vendors/<owner_id>/stores/
    List all stores belonging to a specific vendor.
    """
    stores = Store.objects.filter(owner__id=owner_id)
    if not stores.exists():
        return Response(
            {"error": "No stores found for this vendor."},
            status=status.HTTP_404_NOT_FOUND,
        )
    serializer = StoreSerializer(stores, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)


# --- Product endpoints ---


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def api_store_products(request, store_id):
    """
    GET  /api/stores/<store_id>/products/
        — list all products in a store.
    POST /api/stores/<store_id>/products/
        — add a product to a store (owner only).
    """
    store = get_object_or_404(Store, id=store_id)

    if request.method == "GET":
        products = Product.objects.filter(store=store)
        serializer = ProductSerializer(products, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # POST — only the store owner can add products
    if not request.user.is_merchant:
        return Response(
            {"error": "Only merchants can add products."},
            status=status.HTTP_403_FORBIDDEN,
        )
    if store.owner != request.user:
        return Response(
            {"error": "You can only add products to your own store."},
            status=status.HTTP_403_FORBIDDEN,
        )

    serializer = ProductSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save(store=store)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "DELETE"])
@permission_classes([IsAuthenticated])
def api_product_detail(request, store_id, product_id):
    """
    GET    /api/stores/<store_id>/products/<product_id>/
        — retrieve a single product.
    PUT    /api/stores/<store_id>/products/<product_id>/
        — update a product (owner only).
    DELETE /api/stores/<store_id>/products/<product_id>/
        — delete a product (owner only).
    """
    store = get_object_or_404(Store, id=store_id)
    product = get_object_or_404(Product, id=product_id, store=store)

    if request.method == "GET":
        serializer = ProductSerializer(product)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # PUT / DELETE — only the store owner
    if store.owner != request.user:
        return Response(
            {"error": "You can only modify products in your own store."},
            status=status.HTTP_403_FORBIDDEN,
        )

    if request.method == "PUT":
        serializer = ProductSerializer(
            product, data=request.data, partial=True
        )
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # DELETE
    product.delete()
    return Response(
        {"message": "Product deleted successfully."},
        status=status.HTTP_204_NO_CONTENT,
    )


# --- Review endpoints ---


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def api_product_reviews(request, store_id, product_id):
    """
    GET /api/stores/<store_id>/products/<product_id>/reviews/
    Retrieve all reviews for a product.
    Accessible by both buyers and merchants.
    """
    product = get_object_or_404(Product, id=product_id, store__id=store_id)
    reviews = Review.objects.filter(product=product)
    serializer = ReviewSerializer(reviews, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)
