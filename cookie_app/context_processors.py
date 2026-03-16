def cart_item_count(request):
    """
    Injects the total number of items in the session cart
    into every template context.
    """
    if request.user.is_authenticated and not request.user.is_merchant:
        cart = request.session.get("cart", {})
        count = sum(item["quantity"] for item in cart.values())
        return {"cart_item_count": count}
    return {"cart_item_count": 0}
