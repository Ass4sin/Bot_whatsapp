import logging

import httpx

from app.config import settings

logger = logging.getLogger(__name__)


async def transcribe_audio(audio_bytes: bytes) -> str:
    """Transcribe audio bytes using OpenAI Whisper API.

    WhatsApp sends audio as OGG/Opus format, which Whisper accepts directly.
    """
    async with httpx.AsyncClient() as client:
        response = await client.post(
            "https://api.openai.com/v1/audio/transcriptions",
            headers={"Authorization": f"Bearer {settings.openai_api_key}"},
            data={"model": "whisper-1", "language": "fr"},
            files={"file": ("audio.ogg", audio_bytes, "audio/ogg")},
            timeout=60.0,
        )
        response.raise_for_status()
        result = response.json()
        text = result["text"].strip()
        logger.info("Transcribed audio: %s", text[:100])
        return text
