import asyncio
import logging

from fastapi import APIRouter, Query, Request, Response

from app.handlers.message_handler import handle_message
from app.services.whatsapp import verify_signature

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("")
async def verify_webhook(
    hub_mode: str = Query(alias="hub.mode", default=""),
    hub_verify_token: str = Query(alias="hub.verify_token", default=""),
    hub_challenge: str = Query(alias="hub.challenge", default=""),
) -> Response:
    """Handle WhatsApp webhook verification from Meta."""
    from app.config import settings

    if hub_mode == "subscribe" and hub_verify_token == settings.whatsapp_verify_token:
        logger.info("Webhook verified successfully")
        return Response(content=hub_challenge, media_type="text/plain")
    logger.warning("Webhook verification failed")
    return Response(content="Forbidden", status_code=403)


@router.post("")
async def receive_webhook(request: Request) -> Response:
    """Receive and process WhatsApp webhook events."""
    body = await request.body()

    # Verify signature
    signature = request.headers.get("X-Hub-Signature-256", "")
    if not verify_signature(body, signature):
        logger.warning("Invalid webhook signature")
        return Response(content="Invalid signature", status_code=403)

    data = await request.json()

    # Extract messages from the webhook payload
    try:
        for entry in data.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                messages = value.get("messages", [])
                for message in messages:
                    phone = message["from"]
                    message_type = message["type"]
                    # Process in background to return 200 immediately
                    asyncio.create_task(_process_message(phone, message_type, message))
    except Exception:
        logger.exception("Error processing webhook payload")

    # Always return 200 to acknowledge receipt
    return Response(content="OK", status_code=200)


async def _process_message(phone: str, message_type: str, message: dict) -> None:
    """Process a message in the background."""
    try:
        await handle_message(phone, message_type, message)
    except Exception:
        logger.exception("Error handling message from %s", phone)
