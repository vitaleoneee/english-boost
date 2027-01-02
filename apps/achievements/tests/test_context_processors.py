import pytest
from django.contrib.auth.models import AnonymousUser

from apps.achievements.context_processors import unseen_achievements
from apps.achievements.models import UserAchievement

pytestmark = pytest.mark.django_db


@pytest.fixture
def request_from(rf):
    """Build a request made by the given user."""

    def _request_from(request_user):
        request = rf.get("/")
        request.user = request_user
        return request

    return _request_from


def test_anonymous_user_gets_empty_context(request_from):
    assert unseen_achievements(request_from(AnonymousUser())) == {}


def test_unseen_achievement_is_returned(request_from, user, user_achievement):
    context = unseen_achievements(request_from(user))

    assert context == {"unseen_achievements": [user_achievement]}


def test_seen_achievement_is_not_returned(request_from, user, user_achievement):
    user_achievement.is_seen = True
    user_achievement.save()

    context = unseen_achievements(request_from(user))

    assert context == {"unseen_achievements": []}


def test_other_users_achievement_is_not_returned(
    request_from, user, achievement, django_user_model
):
    other_user = django_user_model.objects.create_user(username="other_user")
    UserAchievement.objects.create(user=other_user, achievement=achievement)

    context = unseen_achievements(request_from(user))

    assert context == {"unseen_achievements": []}
