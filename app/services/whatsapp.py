import hashlib
import hmac
import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


async def send_text_message(phone: str, text: str) -> None:
    """Send a text message via WhatsApp Cloud API."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.whatsapp_api_url,
            headers={
                "Authorization": f"Bearer {settings.whatsapp_api_token}",
                "Content-Type": "application/json",
            },
            json={
                "messaging_product": "whatsapp",
                "to": phone,
                "type": "text",
                "text": {"body": text},
            },
            timeout=30.0,
        )
        if response.status_code != 200:
            logger.error("Failed to send message: %s %s", response.status_code, response.text)


async def send_button_message(phone: str, text: str, buttons: list[dict]) -> None:
    """Send an interactive button message via WhatsApp Cloud API."""
    async with httpx.AsyncClient() as client:
        response = await client.post(
            settings.whatsapp_api_url,
            headers={
                "Authorization": f"Bearer {settings.whatsapp_api_token}",
                "Content-Type": "application/json",
            },
            json={
                "messaging_product": "whatsapp",
                "to": phone,
                "type": "interactive",
                "interactive": {
                    "type": "button",
                    "body": {"text": text},
                    "action": {"buttons": buttons},
                },
            },
            timeout=30.0,
        )
        if response.status_code != 200:
            logger.error("Failed to send button message: %s %s", response.status_code, response.text)


async def download_media(media_id: str) -> bytes:
    """Download media from WhatsApp Cloud API."""
    async with httpx.AsyncClient() as client:
        # First, get the media URL
        url_response = await client.get(
            f"{settings.whatsapp_media_url}/{media_id}",
            headers={"Authorization": f"Bearer {settings.whatsapp_api_token}"},
            timeout=30.0,
        )
        url_response.raise_for_status()
        media_url = url_response.json()["url"]

        # Then download the actual media
        media_response = await client.get(
            media_url,
            headers={"Authorization": f"Bearer {settings.whatsapp_api_token}"},
            timeout=60.0,
        )
        media_response.raise_for_status()
        return media_response.content


def verify_signature(payload: bytes, signature: str) -> bool:
    """Verify the X-Hub-Signature-256 header from WhatsApp webhook."""
    if not settings.whatsapp_app_secret:
        return True  # Skip verification in development
    expected = hmac.new(
        settings.whatsapp_app_secret.encode(),
        payload,
        hashlib.sha256,
    ).hexdigest()
    return hmac.compare_digest(f"sha256={expected}", signature)
