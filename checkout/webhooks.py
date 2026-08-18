from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
import stripe
from django.http import HttpResponse
from checkout import models
from store.models import Order, Product
from django.template.loader import render_to_string
from django.core.mail import send_mail
from paypal.standard.models import ST_PP_COMPLETED
from paypal.standard.ipn.signals import valid_ipn_received

@csrf_exempt
def stripe_webhook(request):
    print('stripe webhook')
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')


    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.STRIPE_ENDPOINT_SECRET
        )
    except ValueError as e:
        print('Invalid payload')
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError as e:
        print('Invalid signature')
        return HttpResponse(status=400)

    # Handle the event
    if event and event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']  # contains a stripe.PaymentIntent
        print('payment_intent.succeeded')
        print(payment_intent.metadata)
        transaction_id = payment_intent.metadata['transaction']
        make_order(transaction_id)
    else:
        # Unexpected event type
        print('Unhandled event type {}'.format(event['type']))

    return HttpResponse(status=200)

@csrf_exempt
def paypal_webhook(sender, **kwargs):
    if sender.payment_status == ST_PP_COMPLETED:
        if sender.receiver_email != settings.PAYPAL_EMAIL:
            return
        print('PaymentIntent was successful')
        make_order(sender.invoice)

valid_ipn_received.connect(paypal_webhook)

def make_order(transaction_id):
    transaction = models.Transaction.objects.get(pk=transaction_id)
    customer = transaction.customer
    order = Order.objects.create(
        first_name=customer.get('first_name', ''),
        last_name=customer.get('last_name', ''),
        email=customer.get('email', ''),
        address=customer.get('address', ''),
        phone=customer.get('phone', ''),
        total=transaction.amount,
        transaction=transaction,
    )
    products = Product.objects.filter(pk__in=[item['id'] for item in transaction.items])
    transaction.status = models.TransactionStatus.Completed
    transaction.save()

    for item in transaction.items:
        product = products.get(pk=item['id'])
        order.orderproduct_set.create(
            product=product,
            price=product.price,
            quantity=item['quantity']
        )

    msg_html = render_to_string('emails/order.html', {
        'order': order,
        'order_products': order.orderproduct_set.all(),
    })

    send_mail(
        subject='Order Completed',
        html_message=msg_html,
        message='Order Completed',
        from_email= 'no-replay@example.com',
        recipient_list= [transaction.customer['email']]
    )