import logging
from datetime import date

from app.services import expense_parser, sheets, transcription, user_service, whatsapp
from app.services.subscription import create_checkout_session
from app.utils.constants import MESSAGES

logger = logging.getLogger(__name__)


async def handle_message(phone: str, message_type: str, message: dict) -> None:
    """Main orchestrator: receive a WhatsApp message and process it."""

    # 1. Get or create user
    user, is_new = await user_service.get_or_create(phone)

    if is_new:
        await whatsapp.send_text_message(phone, MESSAGES["welcome"])
        # Don't return — still process the first message if it's an expense

    # 2. Check subscription
    if not user.is_subscription_active():
        try:
            checkout_url = await create_checkout_session(phone)
            await whatsapp.send_text_message(
                phone, MESSAGES["subscription_expired"].format(checkout_url=checkout_url)
            )
        except Exception:
            logger.exception("Failed to create checkout session for %s", phone)
            await whatsapp.send_text_message(
                phone,
                "Votre essai gratuit est terminé. Contactez-nous pour vous abonner (2€/mois).",
            )
        return

    # 3. Extract text content
    text = await _extract_text(phone, message_type, message)
    if text is None:
        return

    # 4. Handle commands
    command = text.lower().strip()
    if command in ("/aide", "/help", "aide", "help"):
        await whatsapp.send_text_message(phone, MESSAGES["help"])
        return

    if command in ("/bilan", "/resume", "bilan", "bilan du mois"):
        await _send_monthly_summary(phone, user.google_sheet_id)
        return

    if command in ("/lien", "/link", "lien"):
        if user.google_sheet_id:
            url = sheets.get_sheet_url(user.google_sheet_id)
            await whatsapp.send_text_message(phone, f"📊 Votre tableau : {url}")
        else:
            await whatsapp.send_text_message(
                phone, "Vous n'avez pas encore de tableau. Envoyez votre première dépense !"
            )
        return

    # 5. Parse expense
    try:
        expense = await expense_parser.parse_expense(text)
    except Exception:
        logger.exception("Error parsing expense for %s", phone)
        await whatsapp.send_text_message(phone, MESSAGES["error"])
        return

    if expense is None:
        await whatsapp.send_text_message(phone, MESSAGES["expense_not_understood"])
        return

    # 6. Create Google Sheet if first expense
    if not user.google_sheet_id:
        try:
            sheet_id = await sheets.create_user_spreadsheet(phone)
            await user_service.update_sheet_id(user.id, sheet_id)
            user.google_sheet_id = sheet_id
            url = sheets.get_sheet_url(sheet_id)
            await whatsapp.send_text_message(phone, MESSAGES["sheet_created"].format(link=url))
        except Exception:
            logger.exception("Error creating spreadsheet for %s", phone)
            await whatsapp.send_text_message(phone, MESSAGES["error"])
            return

    # 7. Append to Google Sheet + save in DB
    try:
        await sheets.append_expense(user.google_sheet_id, expense, text)
        await user_service.save_expense(user.id, expense, text)
    except Exception:
        logger.exception("Error saving expense for %s", phone)
        await whatsapp.send_text_message(phone, MESSAGES["error"])
        return

    # 8. Confirm to user
    confirmation = MESSAGES["expense_confirmed"].format(
        description=expense.description,
        amount=f"{expense.amount:.2f}",
        currency=expense.currency,
        category=expense.category,
        date=expense.expense_date.strftime("%d/%m/%Y"),
    )
    await whatsapp.send_text_message(phone, confirmation)


async def _extract_text(phone: str, message_type: str, message: dict) -> str | None:
    """Extract text from a message, transcribing audio if needed."""
    if message_type == "text":
        return message.get("text", {}).get("body", "")

    if message_type == "audio":
        try:
            media_id = message["audio"]["id"]
            audio_bytes = await whatsapp.download_media(media_id)
            text = await transcription.transcribe_audio(audio_bytes)
            # Send transcription back to user for transparency
            await whatsapp.send_text_message(
                phone, MESSAGES["transcription_result"].format(text=text)
            )
            return text
        except Exception:
            logger.exception("Error transcribing audio for %s", phone)
            await whatsapp.send_text_message(
                phone, "Désolé, je n'ai pas pu transcrire votre message vocal. Essayez en texte."
            )
            return None

    # Ignore other message types (images, stickers, etc.)
    logger.info("Ignoring message type %s from %s", message_type, phone)
    return None


async def _send_monthly_summary(phone: str, sheet_id: str | None) -> None:
    """Send a monthly expense summary to the user."""
    if not sheet_id:
        await whatsapp.send_text_message(phone, MESSAGES["monthly_summary_empty"])
        return

    try:
        summary = await sheets.get_monthly_summary(sheet_id)
    except Exception:
        logger.exception("Error getting monthly summary for %s", phone)
        await whatsapp.send_text_message(phone, MESSAGES["error"])
        return

    if not summary:
        await whatsapp.send_text_message(phone, MESSAGES["monthly_summary_empty"])
        return

    total = sum(summary.values())
    month_name = date.today().strftime("%B %Y")

    lines = [MESSAGES["monthly_summary_header"].format(month=month_name, total=f"{total:.2f}")]
    for category, amount in sorted(summary.items(), key=lambda x: x[1], reverse=True):
        lines.append(MESSAGES["monthly_summary_line"].format(category=category, amount=f"{amount:.2f}"))

    await whatsapp.send_text_message(phone, "\n".join(lines))
