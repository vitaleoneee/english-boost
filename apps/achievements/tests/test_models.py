import pytest
from django.db import IntegrityError

from apps.achievements.constants import ACHIEVEMENT_TEXTS
from apps.achievements.models import Achievement, UserAchievement

pytestmark = pytest.mark.django_db


def test_title_and_text_come_from_constants(achievement):
    title, text = ACHIEVEMENT_TEXTS["beginner"]

    assert achievement.title == title
    assert achievement.text == text


def test_title_and_text_fall_back_to_db_fields_for_unknown_code():
    achievement = Achievement(
        code="unknown", name="Name from DB", description="Description from DB"
    )

    assert achievement.title == "Name from DB"
    assert achievement.text == "Description from DB"


def test_achievement_str_is_name(achievement):
    assert str(achievement) == "Name from DB"


def test_achievement_defaults(achievement):
    assert achievement.is_secret is False
    assert achievement.icon == "bi-award-fill"


def test_duplicate_code_forbidden(achievement):
    with pytest.raises(IntegrityError):
        Achievement.objects.create(
            code=achievement.code, name="Other", description="Other"
        )


def test_new_user_achievement_is_unseen_and_dated(user_achievement):
    assert user_achievement.is_seen is False
    assert user_achievement.awarded_at is not None


def test_user_achievement_str(user_achievement):
    assert str(user_achievement) == "learner - Name from DB"


def test_same_achievement_twice_forbidden(user_achievement):
    with pytest.raises(IntegrityError):
        UserAchievement.objects.create(
            user=user_achievement.user, achievement=user_achievement.achievement
        )


def test_same_achievement_other_user_allowed(user_achievement, django_user_model):
    other_user = django_user_model.objects.create_user(username="other_user")

    UserAchievement.objects.create(
        user=other_user, achievement=user_achievement.achievement
    )
