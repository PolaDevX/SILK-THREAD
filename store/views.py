from django.shortcuts import render, redirect
from django.core.paginator import Paginator
from .models import Product, Category, Cart, Coupon
from django.http import JsonResponse
from django.utils.translation import gettext as _
import json
from .models import About
from django.contrib import messages
from django.utils import timezone

# Create your views here.


def index(request):
    models = Product.objects.select_related('brand').filter(featured=True)
    return render(request, 'index.html', {'products': models})


def product(request, pid):
    model = Product.objects.get(pk=pid)
    return render(
        request, 'product.html', {'product': model}
    )


def category(request, cid=None):
    cat = None
    query = request.GET.get('query')
    where = {}

    if cid:
        cat = Category.objects.get(pk=cid)
        where['category_id'] = cid

    if query:
        where['name__icontains'] = query
            
    models = Product.objects.filter(**where)
    paginator = Paginator(models, 9)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    return render(
        request, 'category.html', {'page_obj': page_obj, 'cat': cat}
    )


def cart(request):
    session_id = request.session.session_key
    cart_model = Cart.objects.filter(session_id=session_id).last() if session_id else None

    cart_products = []
    subtotal = 0
    discount_total = 0
    coupon_discount = 0

    if cart_model and cart_model.items:
        # خريطة للوصول للكميات برقم الـ ID
        items_map = {item['id']: item['quantity'] for item in cart_model.items}
        
        # جلب المنتجات الموجودة بالسلة
        products = Product.objects.filter(id__in=items_map.keys()).select_related('brand')

        for prod in products:
            # ربط الكمية بالمنتج ليقرأها القالب في product.qty
            prod.qty = items_map.get(prod.id, 1)
            
            # حساب الإجمالي
            item_price = float(prod.price)
            subtotal += item_price * prod.qty

            # حساب الخصم إن وجد
            if hasattr(prod, 'discount') and prod.discount:
                discount_amount = (item_price * (float(prod.discount) / 100)) * prod.qty
                discount_total += discount_amount

            cart_products.append(prod)

    coupon_code = request.session.get('coupon_code')

    if coupon_code:

        coupon = Coupon.objects.filter(
            code__iexact=coupon_code,
            active=True
        ).first()

        if coupon:
            price_after_product_discount = subtotal - discount_total
            coupon_discount = price_after_product_discount * (float(coupon.discount) / 100)
        else:
            request.session.pop('coupon_code', None)


    shipping = 5.0 if cart_products else 0.0
    total = max(0.0, subtotal - discount_total - coupon_discount) + shipping

    context = {
        'cart_products': cart_products,
        'cart_total': subtotal,
        'discount_total': discount_total + coupon_discount,
        'total': total,
    }

    return render(request, 'cart.html', context)


def checkout(request):
    session_id = request.session.session_key
    cart_model = Cart.objects.filter(session_id=session_id).last() if session_id else None

    cart_products = []
    subtotal = 0
    discount_total = 0
    coupon_discount = 0

    if cart_model and cart_model.items:
        items_map = {item['id']: item['quantity'] for item in cart_model.items}
        products = Product.objects.filter(id__in=items_map.keys()).select_related('brand')

        for prod in products:
            prod.qty = items_map.get(prod.id, 1)
            item_price = float(prod.price)
            subtotal += item_price * prod.qty

            if hasattr(prod, 'discount') and prod.discount:
                discount_amount = (item_price * (float(prod.discount) / 100)) * prod.qty
                discount_total += discount_amount

            cart_products.append(prod)

    coupon_code = request.session.get('coupon_code')
    if coupon_code:
        coupon = Coupon.objects.filter(
            code__iexact=coupon_code,
            active=True
        ).first()

        if coupon:
            price_after_prod_discount = subtotal - discount_total
            coupon_discount = price_after_prod_discount * (float(coupon.discount) / 100)
        else:
            request.session.pop('coupon_code', None)

    shipping = 5.0 if cart_products else 0.0
    total = max(0.0, subtotal - discount_total - coupon_discount) + shipping

    context = {
        'cart_products': cart_products,
        'cart_total': subtotal,
        'discount_total': discount_total + coupon_discount,
        'coupon_discount': coupon_discount,
        'shipping': shipping,
        'total': total,
    }

    return render(request, 'checkout.html', context)


def checkout_complete(request):
    Cart.objects.filter(session_id=request.session.session_key).delete()
    return render(
        request, 'checkout-complete.html'
    )

def cart_add(request, pid):
    if not request.session.session_key:
        request.session.create()

    session_id = request.session.session_key
    cart_model = Cart.objects.filter(session_id=session_id).last()

    if cart_model is None:
        cart_model = Cart.objects.create(
            session_id=session_id,
            items=[{'id': pid, 'quantity': 1}]
        )

    else:
        for item in cart_model.items:
            if item['id'] == pid:
                item['quantity'] += 1
                break
        else:
            cart_model.items.append({
                'id': pid,
                'quantity': 1
            })

        cart_model.save()

    return JsonResponse({
        'message': _('The product has been added to your cart'),
        'items_count': sum(item['quantity'] for item in cart_model.items)
    })

def cart_remove(request, pid):
    session = request.session.session_key

    if not session:
        return JsonResponse({})

    cart_model = Cart.objects.filter(session_id=session).last()

    if not cart_model:
        return JsonResponse({})

    cart_model.items = [
        item for item in cart_model.items
        if item['id'] != pid
    ]

    cart_model.save()

    return JsonResponse({
        'message': _('The product has been removed from your cart')
    })


def cart_update(request, pid):
    session = request.session.session_key

    if not session:
        return JsonResponse({'success': False, 'message': _('No active session')})

    cart_model = Cart.objects.filter(session_id=session).last()

    if not cart_model:
        return JsonResponse({'success': False, 'message': _('Cart not found')})

    # قراءة البيانات سواء جاءت عن طريق JSON (من fetch) أو POST عادي
    if request.body:
        try:
            data = json.loads(request.body)
            action = data.get('action')
        except json.JSONDecodeError:
            action = request.POST.get('action')
    else:
        action = request.POST.get('action') or request.GET.get('action')

    # العمل على نسخة جديدة من القائمة لضمان حفظ الـ JSONField
    updated_items = []
    
    for item in cart_model.items:
        if item['id'] == pid:
            if action == 'increase':
                item['quantity'] += 1
                updated_items.append(item)
            elif action == 'decrease':
                item['quantity'] -= 1
                if item['quantity'] > 0:
                    updated_items.append(item)
                # لو وصلت صفر أو أقل لن يضاف للقائمة (يتم حذفه تلقائياً)
        else:
            updated_items.append(item)

    cart_model.items = updated_items
    cart_model.save()

    return JsonResponse({
        'success': True,
        'message': _('Cart updated'),
        'items_count': sum(item['quantity'] for item in cart_model.items)
    })

def apply_coupon(request):
    if request.method == 'POST':
        code = request.POST.get('code', '').strip()

        coupon = Coupon.objects.filter(
            code__iexact=code,
            active=True
        ).first()

        if coupon:
            request.session['coupon_code'] = coupon.code
            messages.success(request, 'Coupon applied successfully!')
        else:
            request.session.pop('coupon_code', None)
            messages.error(request, 'Invalid or expired coupon.')

    return redirect('store.cart')

def about(request):
    about = About.objects.first()
    return render(request, 'about.html', {'about': about})