from .models import Cart, CATEGORY_LABELS

def cart_summary(request):
    cart_id = request.session.get("cart_id")
    count = 0
    if cart_id:
        cart = Cart.objects.filter(id=cart_id).first()
        if cart:
            count = cart.total_items
    return {
        "cart_items_count": count,
        "category_labels": CATEGORY_LABELS,
    }