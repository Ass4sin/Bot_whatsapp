from datetime import datetime, timedelta, timezone

import pytest

from app.models.user import SubscriptionStatus, User


def test_trial_active():
    """Test that a trial user with time remaining is active."""
    user = User(
        phone_number="33612345678",
        subscription_status=SubscriptionStatus.TRIAL,
        trial_ends_at=datetime.now(timezone.utc) + timedelta(days=3),
    )
    assert user.is_subscription_active() is True


def test_trial_expired():
    """Test that a trial user past expiry is inactive."""
    user = User(
        phone_number="33612345678",
        subscription_status=SubscriptionStatus.TRIAL,
        trial_ends_at=datetime.now(timezone.utc) - timedelta(days=1),
    )
    assert user.is_subscription_active() is False


def test_active_subscription():
    """Test that an active subscriber is active."""
    user = User(
        phone_number="33612345678",
        subscription_status=SubscriptionStatus.ACTIVE,
        trial_ends_at=datetime.now(timezone.utc) - timedelta(days=30),
    )
    assert user.is_subscription_active() is True


def test_cancelled_subscription():
    """Test that a cancelled subscriber is inactive."""
    user = User(
        phone_number="33612345678",
        subscription_status=SubscriptionStatus.CANCELLED,
        trial_ends_at=datetime.now(timezone.utc) - timedelta(days=30),
    )
    assert user.is_subscription_active() is False


def test_expired_subscription():
    """Test that an expired subscriber is inactive."""
    user = User(
        phone_number="33612345678",
        subscription_status=SubscriptionStatus.EXPIRED,
        trial_ends_at=datetime.now(timezone.utc) - timedelta(days=30),
    )
    assert user.is_subscription_active() is False
