from datetime import date
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.expense_parser import ExpenseData, parse_expense


def _mock_claude_response(tool_name: str, tool_input: dict):
    """Create a mock Claude API response with a tool use block."""
    block = MagicMock()
    block.type = "tool_use"
    block.name = tool_name
    block.input = tool_input

    response = MagicMock()
    response.content = [block]
    return response


@pytest.mark.asyncio
@patch("app.services.expense_parser.anthropic.AsyncAnthropic")
async def test_parse_expense_pizza(mock_anthropic_class):
    """Test parsing a simple expense: pizza."""
    mock_client = AsyncMock()
    mock_anthropic_class.return_value = mock_client

    mock_client.messages.create.return_value = _mock_claude_response(
        "record_expense",
        {
            "amount": 15.0,
            "currency": "EUR",
            "category": "Nourriture",
            "description": "Pizza",
            "expense_date": "2026-04-01",
        },
    )

    result = await parse_expense("J'ai payé 15 euros pour une pizza ce midi")

    assert result is not None
    assert isinstance(result, ExpenseData)
    assert result.amount == 15.0
    assert result.currency == "EUR"
    assert result.category == "Nourriture"
    assert result.description == "Pizza"
    assert result.expense_date == date(2026, 4, 1)


@pytest.mark.asyncio
@patch("app.services.expense_parser.anthropic.AsyncAnthropic")
async def test_parse_expense_metro(mock_anthropic_class):
    """Test parsing a transport expense."""
    mock_client = AsyncMock()
    mock_anthropic_class.return_value = mock_client

    mock_client.messages.create.return_value = _mock_claude_response(
        "record_expense",
        {
            "amount": 1.90,
            "currency": "EUR",
            "category": "Transport",
            "description": "Métro",
            "expense_date": "2026-04-01",
        },
    )

    result = await parse_expense("métro 1.90")

    assert result is not None
    assert result.amount == 1.90
    assert result.category == "Transport"


@pytest.mark.asyncio
@patch("app.services.expense_parser.anthropic.AsyncAnthropic")
async def test_parse_not_an_expense(mock_anthropic_class):
    """Test that non-expense messages return None."""
    mock_client = AsyncMock()
    mock_anthropic_class.return_value = mock_client

    mock_client.messages.create.return_value = _mock_claude_response(
        "not_an_expense",
        {"reason": "C'est une salutation, pas une dépense"},
    )

    result = await parse_expense("Bonjour, comment ça va ?")

    assert result is None


@pytest.mark.asyncio
@patch("app.services.expense_parser.anthropic.AsyncAnthropic")
async def test_parse_expense_rent(mock_anthropic_class):
    """Test parsing a rent expense."""
    mock_client = AsyncMock()
    mock_anthropic_class.return_value = mock_client

    mock_client.messages.create.return_value = _mock_claude_response(
        "record_expense",
        {
            "amount": 850.0,
            "currency": "EUR",
            "category": "Logement",
            "description": "Loyer",
            "expense_date": "2026-04-01",
        },
    )

    result = await parse_expense("loyer 850 euros")

    assert result is not None
    assert result.amount == 850.0
    assert result.category == "Logement"
    assert result.description == "Loyer"
