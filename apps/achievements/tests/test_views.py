import pytest
from django.urls import reverse

from apps.achievements.models import Achievement, UserAchievement

LIST_URL = reverse("achievements:list")
MARK_SEEN_URL = reverse("achievements:mark-seen")


@pytest.fixture
def secret_achievement(db):
    return Achievement.objects.create(
        code="night-owl", name="Night Owl", description="-", is_secret=True
    )


@pytest.fixture
def other_user_achievement(achievement, django_user_model):
    other_user = django_user_model.objects.create_user(username="other_user")
    return UserAchievement.objects.create(user=other_user, achievement=achievement)


def test_guest_cannot_open_page(client):
    response = client.get(LIST_URL)

    assert response.status_code == 302
    assert response.url.startswith(reverse("account_login"))


def test_not_earned_achievements_are_split_by_secrecy(
    logged_in, achievement, secret_achievement
):
    response = logged_in.get(LIST_URL)

    assert response.status_code == 200
    assert list(response.context["user_achievements"]) == []
    assert response.context["available_achievements"] == [achievement]
    assert response.context["secret_achievements"] == [secret_achievement]


def test_earned_achievements_are_only_in_earned_list(
    logged_in, user, achievement, secret_achievement
):
    earned = UserAchievement.objects.create(user=user, achievement=achievement)
    earned_secret = UserAchievement.objects.create(
        user=user, achievement=secret_achievement
    )

    response = logged_in.get(LIST_URL)

    assert set(response.context["user_achievements"]) == {earned, earned_secret}
    assert response.context["available_achievements"] == []
    assert response.context["secret_achievements"] == []


def test_other_users_achievement_is_not_earned(
    logged_in, achievement, other_user_achievement
):
    response = logged_in.get(LIST_URL)

    assert list(response.context["user_achievements"]) == []
    assert response.context["available_achievements"] == [achievement]


def test_mark_seen_changes_only_own_achievements(
    logged_in, user_achievement, other_user_achievement
):
    response = logged_in.post(MARK_SEEN_URL)

    assert response.status_code == 204
    user_achievement.refresh_from_db()
    other_user_achievement.refresh_from_db()
    assert user_achievement.is_seen
    assert not other_user_achievement.is_seen


def test_guest_cannot_mark_seen(client, user_achievement):
    response = client.post(MARK_SEEN_URL)

    assert response.status_code == 302
    assert response.url.startswith(reverse("account_login"))
    user_achievement.refresh_from_db()
    assert not user_achievement.is_seen


def test_mark_seen_requires_post(logged_in, user_achievement):
    response = logged_in.get(MARK_SEEN_URL)

    assert response.status_code == 405
    user_achievement.refresh_from_db()
    assert not user_achievement.is_seen
