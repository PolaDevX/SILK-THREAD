from django.urls import path
from checkout import webhooks
from . import views
from paypal.standard.ipn.views import ipn

urlpatterns = [
    # path('order', views.make_order, name='checkout.order')
    path('stripe', views.stripe_transaction, name='checkout.stripe'),
    path('paypal', views.paypal_transaction, name='checkout.paypal'),
    path('stripe/config', views.stripe_config, name='checkout.stripe.config'),
    path('stripe/webhook', webhooks.stripe_webhook),
    path('paypal/webhook', ipn, name='checkout.paypal-webhook'),
]
