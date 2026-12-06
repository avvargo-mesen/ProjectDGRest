import stripe
from django.conf import settings

stripe.api_key = settings.STRIPE_API_KEY

def create_stripe_product(product_name):
    product = stripe.Product.create(name=product_name)
    return product.id



def create_stripe_price(amount, product_id):
    price = stripe.Price.create(currency="rub", unit_amount=int(amount) * 100, product=product_id)
    return price.id




def create_stripe_session(price_id):
    session = stripe.checkout.Session.create(success_url="http://localhost:8000/swagger/", line_items=[{"price": price_id, "quantity": 1}],mode="payment")
    return session.id, session.url
