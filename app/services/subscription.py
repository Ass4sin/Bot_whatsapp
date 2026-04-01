import logging

import stripe

from app.config import settings

logger = logging.getLogger(__name__)

stripe.api_key = settings.stripe_secret_key


async def create_checkout_session(phone: str) -> str:
    """Create a Stripe Checkout session for the 2€/month subscription.

    Returns the checkout URL.
    """
    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        line_items=[
            {
                "price": settings.stripe_price_id,
                "quantity": 1,
            }
        ],
        mode="subscription",
        success_url=f"{settings.app_base_url}/stripe/success?phone={phone}",
        cancel_url=f"{settings.app_base_url}/stripe/cancel",
        client_reference_id=phone,
        metadata={"phone": phone},
    )
    logger.info("Created Stripe checkout session for %s", phone)
    return session.url


async def create_customer_portal_session(customer_id: str) -> str:
    """Create a Stripe Customer Portal session for managing subscription."""
    session = stripe.billing_portal.Session.create(
        customer=customer_id,
        return_url=settings.app_base_url,
    )
    return session.url
