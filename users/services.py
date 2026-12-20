import stripe
from django.conf import settings
from rest_framework.exceptions import ValidationError

stripe.api_key = settings.STRIPE_API_KEY


def create_stripe_product(product_name):
    try:
        product = stripe.Product.create(name=product_name)
        return product.id
    except stripe.error.StripeError as e:
        raise ValidationError(f"Ошибка Stripe: {str(e)}")


def create_stripe_price(amount, product_id):
    try:
        price = stripe.Price.create(currency="rub", unit_amount=int(amount) * 100, product=product_id)
        return price.id
    except stripe.error.StripeError as e:
        raise ValidationError(f"Ошибка Stripe: {str(e)}")


def create_stripe_session(price_id):
    try:
        session = stripe.checkout.Session.create(success_url="http://localhost:8000/swagger/",
                                                 line_items=[{"price": price_id, "quantity": 1}], mode="payment")
        return session.id, session.url
    except stripe.error.StripeError as e:
        raise ValidationError(f"Ошибка Stripe: {str(e)}")


def get_stripe_session_status(session_id):
    try:
        session = stripe.checkout.Session.retrieve(session_id)
        return session.payment_status
    except stripe.error.StripeError as e:
        raise ValidationError(f"Ошибка Stripe при получении статуса: {str(e)}")
