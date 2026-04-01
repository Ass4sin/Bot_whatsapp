import logging

import stripe
from fastapi import APIRouter, Request, Response

from app.config import settings
from app.models.user import SubscriptionStatus
from app.services import user_service, whatsapp

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/webhook")
async def stripe_webhook(request: Request) -> Response:
    """Handle Stripe webhook events for subscription management."""
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")

    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, settings.stripe_webhook_secret
        )
    except ValueError:
        logger.error("Invalid Stripe webhook payload")
        return Response(content="Invalid payload", status_code=400)
    except stripe.error.SignatureVerificationError:
        logger.error("Invalid Stripe webhook signature")
        return Response(content="Invalid signature", status_code=400)

    event_type = event["type"]
    data = event["data"]["object"]

    if event_type == "checkout.session.completed":
        await _handle_checkout_completed(data)
    elif event_type == "invoice.paid":
        await _handle_invoice_paid(data)
    elif event_type == "customer.subscription.deleted":
        await _handle_subscription_deleted(data)
    elif event_type == "invoice.payment_failed":
        await _handle_payment_failed(data)

    return Response(content="OK", status_code=200)


async def _handle_checkout_completed(session: dict) -> None:
    """Handle successful checkout — activate subscription."""
    phone = session.get("client_reference_id") or session.get("metadata", {}).get("phone")
    customer_id = session.get("customer")

    if not phone:
        logger.error("No phone in checkout session: %s", session.get("id"))
        return

    await user_service.update_subscription(
        phone,
        stripe_customer_id=customer_id,
        subscription_status=SubscriptionStatus.ACTIVE,
    )
    await whatsapp.send_text_message(
        phone,
        "✅ Abonnement activé ! Merci pour votre confiance.\n"
        "Vous pouvez continuer à envoyer vos dépenses.",
    )
    logger.info("Subscription activated for %s", phone)


async def _handle_invoice_paid(invoice: dict) -> None:
    """Handle successful recurring payment."""
    customer_id = invoice.get("customer")
    if not customer_id:
        return

    user = await user_service.get_user_by_stripe_customer(customer_id)
    if user:
        await user_service.update_subscription(
            user.phone_number,
            subscription_status=SubscriptionStatus.ACTIVE,
        )
        logger.info("Invoice paid for %s", user.phone_number)


async def _handle_subscription_deleted(subscription: dict) -> None:
    """Handle subscription cancellation."""
    customer_id = subscription.get("customer")
    if not customer_id:
        return

    user = await user_service.get_user_by_stripe_customer(customer_id)
    if user:
        await user_service.update_subscription(
            user.phone_number,
            subscription_status=SubscriptionStatus.CANCELLED,
        )
        await whatsapp.send_text_message(
            user.phone_number,
            "Votre abonnement a été annulé. Vos données restent accessibles dans Google Sheets.\n"
            "Vous pouvez vous réabonner à tout moment.",
        )
        logger.info("Subscription cancelled for %s", user.phone_number)


async def _handle_payment_failed(invoice: dict) -> None:
    """Handle failed payment — notify user."""
    customer_id = invoice.get("customer")
    if not customer_id:
        return

    user = await user_service.get_user_by_stripe_customer(customer_id)
    if user:
        await whatsapp.send_text_message(
            user.phone_number,
            "⚠️ Le paiement de votre abonnement a échoué.\n"
            "Veuillez vérifier votre moyen de paiement pour continuer à utiliser Budget Bot.",
        )
        logger.info("Payment failed for %s", user.phone_number)
