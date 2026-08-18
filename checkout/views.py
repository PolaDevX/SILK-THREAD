from django.shortcuts import render, redirect
from django.template.loader import render_to_string
from checkout.forms import UserInfoForm
from checkout.models import Transaction, PaymentMethod
from store.models import Cart, Product, Order
from django.core.mail import send_mail
import math
import stripe
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.utils.translation import gettext as _
from paypal.standard.forms import PayPalPaymentsForm
from django.urls import reverse
from checkout.forms import UserInfoForm, MyPayPalPaymentsForm


# Create your views here.


# def make_order(request):
#     if request.method != 'POST':
#         return redirect('store.checkout')

#     form = UserInfoForm(request.POST)

#     if form.is_valid():
#         cart = Cart.objects.filter(
#             session_id=request.session.session_key
#         ).last()

#         products = Product.objects.filter(
#             pk__in=[item['id'] for item in cart.items]
#         )

#         total = 0

#         for item in cart.items:
#             product = products.get(pk=item['id'])
#             quantity = item['quantity']
#             total += product.price * quantity

#         if total <= 0:
#             return redirect('store.checkout')

#         order = Order.objects.create(
#             first_name=form.cleaned_data['first_name'],
#             last_name=form.cleaned_data['last_name'],
#             email=form.cleaned_data['email'],
#             address=form.cleaned_data['address'],
#             phone=form.cleaned_data['phone'],
#             total=total,
#         )

#         for item in cart.items:
#             product = products.get(pk=item['id'])

#             order.orderproduct_set.create(
#                 product=product,
#                 price=product.price,
#                 quantity=item['quantity'],
#             )

#         send_order_email(order)

#         Cart.objects.filter(
#             session_id=request.session.session_key
#         ).delete()

#         return redirect('store.checkout_complete')

#     else:
#         return redirect('store.checkout')

def stripe_config(request):
    return JsonResponse({
        'public_key': settings.STRIPE_PUBLISHABLE_KEY,
    })

def stripe_transaction(request):
    transaction = make_transaction(request, PaymentMethod.STRIPE)
    
    if not transaction:
        return JsonResponse({
            'message': _('Please enter valid information')
        }, status=400)
    
    stripe.api_key = settings.STRIPE_SECRET_KEY

    intent = stripe.PaymentIntent.create(
        amount=transaction.amount * 100,
        currency=settings.CURRENCY,
        payment_method_types=['card'],
        metadata={
            'transaction': transaction.id,
        }
    )

    return JsonResponse({
        'client_secret': intent['client_secret']
    })

def paypal_transaction(request):
    transaction = make_transaction(request, PaymentMethod.PAYPAL)

    if not transaction:
        return JsonResponse({
            'message': _('Please enter valid information')
        }, status=400)   
    
    form = MyPayPalPaymentsForm(initial={
        'business': settings.PAYPAL_EMAIL,
        'amount' : transaction.amount,
        'invoice': transaction.id,
        'currency_code': settings.CURRENCY,
        'return_url': f'http://{request.get_host()}{reverse("store.checkout_complete")}',
        'cancel_url': f'http://{request.get_host()}{reverse("store.checkout")}',
        'notify_url': f'http://{request.get_host()}{reverse("checkout.paypal-webhook")}',
    })

    return HttpResponse(form.render_form())

def make_transaction(request, pm):

    form = UserInfoForm(request.POST)

    if form.is_valid():
        cart = Cart.objects.filter(
            session_id=request.session.session_key
        ).last()

        products = Product.objects.filter(
            pk__in=[item['id'] for item in cart.items]
        )

        total = 0

        for item in cart.items:
            product = products.get(pk=item['id'])
            quantity = item['quantity']
            total += product.price * quantity

        if total <= 0:
            return None

        return Transaction.objects.create(
            customer=form.cleaned_data,
            session=request.session.session_key,
            payment_method=pm,
            items=cart.items,
            amount=math.ceil(total),
        )

    else:
        return redirect('store.checkout')

def send_order_email(order):
    order_products = order.orderproduct_set.all()

    msg_html = render_to_string('emails/order.html', {
        'order': order,
        'order_products': order_products,
    })

    send_mail(
        subject='Order Completed',
        html_message=msg_html,
        message=msg_html,
        from_email='no-reply@example.com',
        recipient_list=[order.email],
    )