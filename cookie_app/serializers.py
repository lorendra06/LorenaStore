"""
Serializers for the REST API.

Each serializer maps a Django model to its JSON representation.
Read-only computed fields (e.g. usernames, names resolved from
foreign keys) are added alongside their writable ID counterparts
so API consumers receive human-readable context without extra
requests.
"""

from rest_framework import serializers
from .models import Store, Product, Review, OrderItem


class ProductSerializer(serializers.ModelSerializer):
    """
    Serializer for the Product model.

    Exposes the store's name as a read-only field alongside the
    writable store foreign key, so clients receive both the ID
    and the human-readable name in a single response.
    """

    # Resolved from the related Store; not writable by the client
    store_name = serializers.CharField(source="store.name", read_only=True)

    class Meta:
        model = Product
        fields = ["id", "name", "price", "store", "store_name"]
        # id and store_name are never set directly by the client
        read_only_fields = ["id", "store_name"]


class ReviewSerializer(serializers.ModelSerializer):
    """
    Serializer for the Review model.

    Includes resolved read-only fields for the customer's username
    and the product's name. The customer and verified fields are
    set server-side and are therefore not writable by the client.
    """

    # Resolved from the related User; not writable by the client
    customer_username = serializers.CharField(
        source="customer.username", read_only=True
    )
    # Resolved from the related Product; not writable by the client
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = Review
        fields = [
            "id",
            "product",
            "product_name",
            "customer",
            "customer_username",
            "rating",
            "comment",
            "verified",
        ]
        # customer and verified are assigned by the view, not the client
        read_only_fields = [
            "id",
            "customer",
            "customer_username",
            "product_name",
            "verified",
        ]


class StoreSerializer(serializers.ModelSerializer):
    """
    Serializer for the Store model.

    Includes a nested, read-only list of all products belonging to
    the store and the owner's username resolved from the related
    User. The owner field is assigned by the view from the
    authenticated user and is therefore not writable by the client.
    """

    # Resolved from the related User; not writable by the client
    owner_username = serializers.CharField(
        source="owner.username", read_only=True
    )
    # Nested serializer — returns full product objects, not just IDs
    products = ProductSerializer(many=True, read_only=True)

    class Meta:
        model = Store
        fields = ["id", "name", "owner", "owner_username", "products"]
        # owner is set by the view from request.user
        read_only_fields = ["id", "owner", "owner_username"]


class OrderItemSerializer(serializers.ModelSerializer):
    """
    Serializer for the OrderItem model.

    Exposes the product's name as a read-only field alongside the
    writable product foreign key. The price is stored at the moment
    of purchase and is set by the view, so it is read-only here.
    """

    # Resolved from the related Product; not writable by the client
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product",
            "product_name",
            "quantity",
            "price",
        ]
        # price is captured at purchase time and set by the view
        read_only_fields = ["id", "product_name", "price"]
