from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """
    Custom user model that extends Django's AbstractUser.

    Adds the `is_merchant` field to distinguish between regular customers
    and merchants (those who can own stores and sell products).
    """

    is_merchant = models.BooleanField(default=False)

    def __str__(self):
        return self.username


class Store(models.Model):
    """
    Represents a store owned by a merchant user.

    Each store belongs to a single user (owner). A user can own multiple
    stores. If the user is deleted, the store will be automatically
    deleted as well (CASCADE).
    """

    name = models.CharField(max_length=255)
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="stores"
    )

    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Represents a product available in a store.

    Each product belongs to a single store and has a name and a price.
    If the store is deleted, all associated products will be deleted (CASCADE).
    """

    name = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    store = models.ForeignKey(
        Store, on_delete=models.CASCADE, related_name="products"
    )

    def __str__(self):
        return self.name


class Order(models.Model):
    """
    Represents the header of an order placed by a customer.

    Stores a reference to the customer, the timestamp of the order, and
    the total price. Individual product details are stored in the
    OrderItem model, linked to this class via a foreign key.
    """

    # This remains as the "header" of the order
    customer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="orders"
    )
    # Added a timestamp to know when the order was placed
    created_at = models.DateTimeField(auto_now_add=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"Order #{self.id} by {self.customer.username}"


class OrderItem(models.Model):
    """
    Represents an individual product within an order.

    Links multiple products to a single Order. Stores the quantity and
    the price of the product at the time of purchase, preserving the
    correct purchase history even if the product price changes later.
    """

    # This links multiple products to a single Order
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items"
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    # It's good practice to save the price at the moment of purchase
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return (
            f"{self.quantity} x {self.product.name} (Order #{self.order.id})"
        )


class Review(models.Model):
    """
    Represents a review left by a customer for a product.

    Contains a numeric rating, a text comment, and a `verified` field
    that indicates whether the reviewer actually purchased the product.
    A user can leave reviews for multiple products, and a product can
    receive reviews from multiple users.
    """

    product = models.ForeignKey(
        Product, on_delete=models.CASCADE, related_name="reviews"
    )
    customer = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="reviews"
    )
    rating = models.PositiveIntegerField()
    comment = models.TextField()
    verified = models.BooleanField(
        default=False
    )  # True if buyer purchased the product

    def __str__(self):
        status = "Verified" if self.verified else "Unverified"
        return (
            f"[{status}] Review of {self.product.name}"
            f" by {self.customer.username}"
        )


class CartItem(models.Model):
    """
    Represents an individual product in the shopping cart.

    Acts as the through model between Cart and Product, allowing the
    quantity of each product added to the cart to be stored separately.
    """

    cart = models.ForeignKey("Cart", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"


class Cart(models.Model):
    """
    Represents the shopping cart of a user.

    Each user can have only one cart (OneToOne). Products are managed
    through the CartItem intermediary model, which also stores the
    quantity of each product. The cart is automatically deleted if
    the user is deleted.
    """

    customer = models.OneToOneField(
        User, on_delete=models.CASCADE, related_name="cart"
    )
    products = models.ManyToManyField(Product, through="CartItem")

    def __str__(self):
        return f"Cart of {self.customer.username}"
