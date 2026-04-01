import json
import logging
from dataclasses import dataclass
from datetime import date

import anthropic

from app.config import settings
from app.utils.constants import EXPENSE_CATEGORIES

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Tu es un assistant qui extrait les dépenses financières depuis des messages en français.

Catégories disponibles : {categories}

Analyse le message de l'utilisateur et détermine s'il décrit une dépense.

Règles :
- Si le message décrit une dépense, utilise l'outil "record_expense" pour l'enregistrer.
- Si le message ne décrit PAS une dépense (salutation, question, etc.), utilise l'outil "not_an_expense".
- Déduis la catégorie la plus appropriée parmi la liste.
- Si aucune date n'est mentionnée, utilise la date d'aujourd'hui : {today}.
- "Ce midi" = aujourd'hui, "hier" = hier, etc.
- Le montant doit être un nombre décimal (ex: 15.00, pas "15 euros").
- La devise par défaut est EUR.
""".format(categories=", ".join(EXPENSE_CATEGORIES), today="{today}")

TOOLS = [
    {
        "name": "record_expense",
        "description": "Enregistre une dépense extraite du message de l'utilisateur.",
        "input_schema": {
            "type": "object",
            "properties": {
                "amount": {
                    "type": "number",
                    "description": "Montant de la dépense (ex: 15.50)",
                },
                "currency": {
                    "type": "string",
                    "description": "Devise (ex: EUR, USD)",
                    "default": "EUR",
                },
                "category": {
                    "type": "string",
                    "description": "Catégorie de la dépense",
                    "enum": EXPENSE_CATEGORIES,
                },
                "description": {
                    "type": "string",
                    "description": "Description courte de la dépense (ex: Pizza, Métro, Courses)",
                },
                "expense_date": {
                    "type": "string",
                    "description": "Date de la dépense au format YYYY-MM-DD",
                },
            },
            "required": ["amount", "category", "description", "expense_date"],
        },
    },
    {
        "name": "not_an_expense",
        "description": "Le message ne contient pas de dépense.",
        "input_schema": {
            "type": "object",
            "properties": {
                "reason": {
                    "type": "string",
                    "description": "Raison pour laquelle ce n'est pas une dépense",
                }
            },
            "required": ["reason"],
        },
    },
]


@dataclass
class ExpenseData:
    amount: float
    currency: str
    category: str
    description: str
    expense_date: date


async def parse_expense(text: str) -> ExpenseData | None:
    """Parse an expense from a French text message using Claude API.

    Returns ExpenseData if the message describes an expense, None otherwise.
    """
    client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)
    today = date.today().isoformat()

    try:
        response = await client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=300,
            system=SYSTEM_PROMPT.replace("{today}", today),
            tools=TOOLS,
            messages=[{"role": "user", "content": text}],
        )

        # Extract the tool use from the response
        for block in response.content:
            if block.type == "tool_use":
                if block.name == "record_expense":
                    data = block.input
                    return ExpenseData(
                        amount=float(data["amount"]),
                        currency=data.get("currency", "EUR"),
                        category=data["category"],
                        description=data["description"],
                        expense_date=date.fromisoformat(data["expense_date"]),
                    )
                elif block.name == "not_an_expense":
                    logger.info("Not an expense: %s", block.input.get("reason", ""))
                    return None

        logger.warning("No tool use in response: %s", response.content)
        return None

    except Exception:
        logger.exception("Error parsing expense from: %s", text[:100])
        raise
