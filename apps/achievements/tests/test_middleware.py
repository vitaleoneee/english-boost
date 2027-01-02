from unittest.mock import MagicMock, patch

import pytest
from django.contrib.auth.models import AnonymousUser

from apps.achievements.middleware import DailyCheckMiddleware
from redis_service import r


@pytest.fixture
def visit(rf, user):
    """Send one request through the middleware."""
    middleware = DailyCheckMiddleware(lambda request: "response")

    def _visit(request_user=user):
        request = rf.get("/")
        request.user = request_user
        return middleware(request)

    return _visit


@patch("apps.achievements.checker.AchievementChecker")
def test_response_is_passed_through(checker_class: MagicMock, visit):
    assert visit() == "response"


@patch("apps.achievements.checker.AchievementChecker")
def test_anonymous_user_is_not_checked(checker_class: MagicMock, visit):
    visit(AnonymousUser())

    checker_class.assert_not_called()
    assert r.keys() == []


@patch("apps.achievements.checker.AchievementChecker")
def test_day_is_checked_once_a_day(checker_class: MagicMock, visit, set_time, user):
    set_time(day=10, hour=12)
    visit()
    set_time(day=10, hour=18)
    visit()

    checker_class.assert_called_once_with(user)
    checker_class.return_value.check_day_count.assert_called_once_with()


@patch("apps.achievements.checker.AchievementChecker")
def test_day_is_checked_again_next_day(checker_class: MagicMock, visit, set_time):
    set_time(day=10, hour=12)
    visit()
    set_time(day=11, hour=12)
    visit()

    assert checker_class.return_value.check_day_count.call_count == 2


@patch("apps.achievements.checker.AchievementChecker")
def test_day_changes_at_local_midnight(checker_class: MagicMock, visit, set_time):
    set_time(day=10, hour=23)
    visit()
    set_time(day=11, hour=1)
    visit()

    assert checker_class.return_value.check_day_count.call_count == 2


@pytest.mark.parametrize("hour", [0, 1, 4])
@patch("apps.achievements.checker.AchievementChecker")
def test_night_visit_is_checked(checker_class: MagicMock, visit, set_time, hour):
    set_time(day=10, hour=hour)
    visit()

    checker_class.return_value.check_night_achievement.assert_called_once_with()


@pytest.mark.parametrize("hour", [5, 12, 23])
@patch("apps.achievements.checker.AchievementChecker")
def test_day_visit_is_not_checked_as_night(
    checker_class: MagicMock, visit, set_time, hour
):
    set_time(day=10, hour=hour)
    visit()

    checker_class.return_value.check_night_achievement.assert_not_called()


@patch("apps.achievements.checker.AchievementChecker")
def test_night_is_checked_once_a_night(checker_class: MagicMock, visit, set_time):
    set_time(day=10, hour=1)
    visit()
    set_time(day=10, hour=4)
    visit()

    checker_class.return_value.check_night_achievement.assert_called_once_with()
