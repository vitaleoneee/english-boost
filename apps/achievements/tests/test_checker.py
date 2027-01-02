import pytest
from django.core.management import call_command

from apps.achievements.checker import AchievementChecker
from apps.achievements.models import Achievement, UserAchievement
from apps.dictionary.models import Word
from redis_service import r

pytestmark = pytest.mark.django_db


@pytest.fixture
def all_achievements():
    call_command("sync_achievements", verbosity=0)


def set_counter(user, name, value):
    r.set(f"{user.username}:{user.id}:{name}", value)


def add_words(user, count):
    # bulk_create skips the model hook, so nothing is granted in advance
    Word.objects.bulk_create(
        Word(user=user, english_name=f"word{i}", russian_name="слово")
        for i in range(count)
    )


def test_night_owl_is_granted_right_after_midnight(user, set_time):
    Achievement.objects.create(code="night-owl", name="Night Owl", description="-")
    set_time(day=10, hour=0)

    assert AchievementChecker(user).check_night_achievement() == ["night-owl"]


def test_day_counter_changes_at_local_midnight(user, set_time):
    set_time(day=10, hour=23)
    AchievementChecker(user).check_day_count()
    set_time(day=11, hour=1)
    AchievementChecker(user).check_day_count()

    assert r.get(f"{user.username}:{user.id}:day_counter") == "2"


@pytest.mark.parametrize(
    "count, expected",
    [
        (4, []),
        (5, ["beginner"]),
        (10, ["beginner", "first-ten"]),
        (50, ["beginner", "first-ten", "vocabulary-builder"]),
        (100, ["beginner", "first-ten", "vocabulary-builder", "vocabulary-master"]),
        (
            1000,
            [
                "beginner",
                "first-ten",
                "vocabulary-builder",
                "vocabulary-master",
                "one-thousand-words",
            ],
        ),
    ],
)
def test_word_count(user, all_achievements, count, expected):
    add_words(user, count)

    assert AchievementChecker(user).check_word_count() == expected


@pytest.mark.parametrize("count, expected", [(9, []), (10, ["the-cleaner"])])
def test_deleted_words(user, all_achievements, count, expected):
    set_counter(user, "del_counter", count)

    assert AchievementChecker(user).check_deleted_words() == expected


@pytest.mark.parametrize(
    "count, expected",
    [
        (0, []),
        (1, ["first-review"]),
        (10, ["first-review", "power-of-repetition"]),
        (100, ["first-review", "power-of-repetition", "memory-champion"]),
    ],
)
def test_srs_answers_count(user, all_achievements, count, expected):
    set_counter(user, "srs_session_counter", count)

    assert AchievementChecker(user).check_srs_session_count() == expected


@pytest.mark.parametrize(
    "streak, expected",
    [
        (4, []),
        (5, ["iron-focus"]),
        (10, ["iron-focus", "perfect-session"]),
    ],
)
def test_srs_correct_streak(user, all_achievements, streak, expected):
    set_counter(user, "srs_accuracy_counter", streak)

    assert AchievementChecker(user).check_srs_accuracy_counter() == expected


@pytest.mark.parametrize(
    "days_before, expected",
    [
        (0, ["first-day"]),
        (6, ["first-day", "disciplined-learner"]),
        (29, ["first-day", "disciplined-learner", "like-clockwork"]),
    ],
)
def test_day_count(user, all_achievements, set_time, days_before, expected):
    set_time(day=10, hour=12)
    set_counter(user, "day_counter", days_before)
    set_counter(user, "last_day_check", "2026-01-09")

    assert AchievementChecker(user).check_day_count() == expected


def test_same_day_is_counted_once(user):
    AchievementChecker(user).check_day_count()
    AchievementChecker(user).check_day_count()

    assert r.get(f"{user.username}:{user.id}:day_counter") == "1"


@pytest.mark.parametrize("last_day", ["2026-01-08", "2026-01-01"])
def test_missed_day_restarts_the_count(user, set_time, last_day):
    set_time(day=10, hour=12)
    set_counter(user, "day_counter", 5)
    set_counter(user, "last_day_check", last_day)

    AchievementChecker(user).check_day_count()

    assert r.get(f"{user.username}:{user.id}:day_counter") == "1"


def test_every_other_day_is_not_days_in_a_row(user, all_achievements, set_time):
    for day in range(1, 14, 2):  # 7 visits
        set_time(day=day, hour=12)
        AchievementChecker(user).check_day_count()

    assert list(
        UserAchievement.objects.values_list("achievement__code", flat=True)
    ) == ["first-day"]


def test_seven_days_in_a_row(user, all_achievements, set_time):
    for day in range(1, 8):
        set_time(day=day, hour=12)
        AchievementChecker(user).check_day_count()

    assert UserAchievement.objects.filter(
        achievement__code="disciplined-learner"
    ).exists()


def test_night_owl_is_not_granted_during_the_day(user, all_achievements, set_time):
    set_time(day=10, hour=5)

    assert AchievementChecker(user).check_night_achievement() == []


def test_achievement_is_granted_only_once(user, all_achievements):
    set_counter(user, "del_counter", 10)
    AchievementChecker(user).check_deleted_words()

    assert AchievementChecker(user).check_deleted_words() == []
    assert UserAchievement.objects.filter(user=user).count() == 1


def test_other_users_achievement_does_not_block_granting(
    user, all_achievements, django_user_model
):
    other_user = django_user_model.objects.create_user(username="other_user")
    set_counter(other_user, "del_counter", 10)
    AchievementChecker(other_user).check_deleted_words()
    set_counter(user, "del_counter", 10)

    assert AchievementChecker(user).check_deleted_words() == ["the-cleaner"]


def test_missing_achievement_is_skipped_with_warning(user, caplog):
    set_counter(user, "del_counter", 10)

    assert AchievementChecker(user).check_deleted_words() == []
    assert "'the-cleaner' is missing" in caplog.text
    assert not UserAchievement.objects.exists()
