from datetime import UTC, datetime
from zoneinfo import ZoneInfo

import pytest
from django.conf import settings

from apps.achievements.models import Achievement, UserAchievement


@pytest.fixture
def set_time(monkeypatch):
    """Freeze the current time, given as local time of the project."""

    def _set_time(day, hour):
        local = datetime(2026, 1, day, hour, tzinfo=ZoneInfo(settings.TIME_ZONE))
        monkeypatch.setattr("django.utils.timezone.now", lambda: local.astimezone(UTC))

    return _set_time


@pytest.fixture
def achievement(db):
    return Achievement.objects.create(
        code="beginner", name="Name from DB", description="Description from DB"
    )


@pytest.fixture
def user_achievement(user, achievement):
    return UserAchievement.objects.create(user=user, achievement=achievement)
