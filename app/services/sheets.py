import asyncio
import base64
import json
import logging
from datetime import date, datetime

import gspread
from google.oauth2.service_account import Credentials

from app.config import settings
from app.services.expense_parser import ExpenseData
from app.utils.constants import SHEET_COLUMNS

logger = logging.getLogger(__name__)

SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]


def _get_gspread_client() -> gspread.Client:
    """Create an authenticated gspread client from base64-encoded credentials."""
    creds_json = base64.b64decode(settings.google_sheets_credentials_base64)
    creds_dict = json.loads(creds_json)
    credentials = Credentials.from_service_account_info(creds_dict, scopes=SCOPES)
    return gspread.authorize(credentials)


async def create_user_spreadsheet(phone: str) -> str:
    """Create a new Google Sheet for a user and return the sheet ID."""

    def _create():
        client = _get_gspread_client()
        title = f"Budget Bot - {phone}"
        spreadsheet = client.create(title)

        # Set up the header row
        worksheet = spreadsheet.sheet1
        worksheet.update_title("Dépenses")
        worksheet.update("A1:F1", [SHEET_COLUMNS])

        # Format header row (bold)
        worksheet.format("A1:F1", {"textFormat": {"bold": True}})

        # Set column widths for better readability
        worksheet.update_acell("A1", SHEET_COLUMNS[0])

        # Make the sheet accessible via link
        spreadsheet.share("", perm_type="anyone", role="reader")

        logger.info("Created spreadsheet %s for %s", spreadsheet.id, phone)
        return spreadsheet.id

    return await asyncio.to_thread(_create)


async def append_expense(sheet_id: str, expense: ExpenseData, raw_message: str) -> None:
    """Append an expense row to the user's Google Sheet."""

    def _append():
        client = _get_gspread_client()
        spreadsheet = client.open_by_key(sheet_id)
        worksheet = spreadsheet.sheet1

        row = [
            expense.expense_date.isoformat(),
            float(expense.amount),
            expense.currency,
            expense.category,
            expense.description,
            raw_message,
        ]
        worksheet.append_row(row, value_input_option="USER_ENTERED")
        logger.info("Appended expense to sheet %s: %s", sheet_id, expense.description)

    await asyncio.to_thread(_append)


async def get_monthly_summary(sheet_id: str) -> dict[str, float]:
    """Get expense totals by category for the current month."""

    def _summarize():
        client = _get_gspread_client()
        spreadsheet = client.open_by_key(sheet_id)
        worksheet = spreadsheet.sheet1

        records = worksheet.get_all_records()
        today = date.today()
        current_month = today.strftime("%Y-%m")

        summary: dict[str, float] = {}
        for record in records:
            record_date = str(record.get("Date", ""))
            if record_date.startswith(current_month):
                category = str(record.get("Catégorie", "Autre"))
                amount = float(record.get("Montant", 0))
                summary[category] = summary.get(category, 0) + amount

        return summary

    return await asyncio.to_thread(_summarize)


def get_sheet_url(sheet_id: str) -> str:
    """Return the URL of a Google Sheet."""
    return f"https://docs.google.com/spreadsheets/d/{sheet_id}"
