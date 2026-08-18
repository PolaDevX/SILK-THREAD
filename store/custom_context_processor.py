from store.models import Category, Cart, Product

def store_website(request):
    categories = Category.objects.order_by('order')

    cart = Cart.objects.filter(
        session_id=request.session.session_key
    ).last()

    cart_total = 0
    discount_total = 0
    total = 0
    cart_product = []

    if cart:
        product_ids = [item['id'] for item in cart.items]

        cart_product = Product.objects.filter(pk__in=product_ids)

        for product in cart_product:
            for item in cart.items:
                if item['id'] == product.id:
                    quantity = item['quantity']
                    cart_total += product.price * quantity

                    discount = product.price * product.discount / 100
                    discount_total += discount * quantity
                    break

        total = cart_total - discount_total

    return {
        'categories': categories,
        'cart_products': cart_product,
        'cart_total': cart_total,
        'discount_total': discount_total,
        'total': total,
    }