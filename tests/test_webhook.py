import pytest


@pytest.mark.asyncio
async def test_webhook_verification_success(client):
    """Test WhatsApp webhook verification with correct token."""
    response = await client.get(
        "/webhook",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "test-token",
            "hub.challenge": "challenge_code_123",
        },
    )
    assert response.status_code == 200
    assert response.text == "challenge_code_123"


@pytest.mark.asyncio
async def test_webhook_verification_failure(client):
    """Test WhatsApp webhook verification with wrong token."""
    response = await client.get(
        "/webhook",
        params={
            "hub.mode": "subscribe",
            "hub.verify_token": "wrong-token",
            "hub.challenge": "challenge_code_123",
        },
    )
    assert response.status_code == 403


@pytest.mark.asyncio
async def test_webhook_post_returns_200(client):
    """Test that webhook POST always returns 200."""
    payload = {
        "object": "whatsapp_business_account",
        "entry": [
            {
                "id": "123",
                "changes": [
                    {
                        "value": {
                            "messaging_product": "whatsapp",
                            "metadata": {"phone_number_id": "123456789"},
                            "messages": [],
                        },
                        "field": "messages",
                    }
                ],
            }
        ],
    }
    response = await client.post("/webhook", json=payload)
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check endpoint."""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
