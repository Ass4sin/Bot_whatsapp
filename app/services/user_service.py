import logging
from datetime import date

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import async_session
from app.models.expense import Expense
from app.models.user import User
from app.services.expense_parser import ExpenseData

logger = logging.getLogger(__name__)


async def get_or_create(phone: str) -> tuple[User, bool]:
    """Get an existing user or create a new one. Returns (user, is_new)."""
    async with async_session() as session:
        result = await session.execute(select(User).where(User.phone_number == phone))
        user = result.scalar_one_or_none()

        if user:
            return user, False

        user = User(phone_number=phone)
        session.add(user)
        await session.commit()
        await session.refresh(user)
        logger.info("Created new user for phone: %s", phone)
        return user, True


async def update_sheet_id(user_id: int, sheet_id: str) -> None:
    """Update the Google Sheet ID for a user."""
    async with async_session() as session:
        result = await session.execute(select(User).where(User.id == user_id))
        user = result.scalar_one()
        user.google_sheet_id = sheet_id
        await session.commit()


async def update_subscription(phone: str, **kwargs) -> None:
    """Update subscription fields for a user."""
    async with async_session() as session:
        result = await session.execute(select(User).where(User.phone_number == phone))
        user = result.scalar_one_or_none()
        if user:
            for key, value in kwargs.items():
                setattr(user, key, value)
            await session.commit()


async def save_expense(user_id: int, expense: ExpenseData, raw_message: str) -> None:
    """Save an expense record to the database."""
    async with async_session() as session:
        db_expense = Expense(
            user_id=user_id,
            raw_message=raw_message,
            amount=expense.amount,
            currency=expense.currency,
            category=expense.category,
            description=expense.description,
            expense_date=expense.expense_date,
        )
        session.add(db_expense)
        await session.commit()


async def get_user_by_phone(phone: str) -> User | None:
    """Get a user by phone number."""
    async with async_session() as session:
        result = await session.execute(select(User).where(User.phone_number == phone))
        return result.scalar_one_or_none()


async def get_user_by_stripe_customer(customer_id: str) -> User | None:
    """Get a user by Stripe customer ID."""
    async with async_session() as session:
        result = await session.execute(
            select(User).where(User.stripe_customer_id == customer_id)
        )
        return result.scalar_one_or_none()
