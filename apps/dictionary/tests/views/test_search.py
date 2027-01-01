import pytest
from django.urls import reverse

from apps.dictionary.choices import (
    LanguageLevel,
    PartOfSpeech,
    StudyStatus,
    UsageRegister,
)
from apps.dictionary.models import Topic, Word

SEARCH_URL = reverse("dictionary:search-words")


def found_words(response):
    return sorted(row.record.english_name for row in response.context["words"])


@pytest.fixture
def dictionary(user, django_user_model):
    """Two words of the user that differ in every filter, and a foreign one."""
    food = Topic.objects.create(code="food", name="Food")
    fruit = Topic.objects.create(code="fruit", name="Fruit")

    apple = Word.objects.create(
        user=user,
        english_name="apple",
        russian_name="яблоко",
        status=StudyStatus.PROCESS,
        level=LanguageLevel.A1,
        part_of_speech=PartOfSpeech.NOUN,
        register=UsageRegister.NEUTRAL,
    )
    apple.topics.add(food, fruit)
    Word.objects.create(
        user=user,
        english_name="run",
        russian_name="бежать",
        status=StudyStatus.LEARNED,
        level=LanguageLevel.B2,
        part_of_speech=PartOfSpeech.VERB,
        register=UsageRegister.FORMAL,
    )

    other_user = django_user_model.objects.create_user(username="other_user")
    Word.objects.create(
        user=other_user, english_name="pineapple", russian_name="ананас"
    )


@pytest.mark.parametrize(
    "params, expected",
    [
        ({}, ["apple", "run"]),
        ({"q": "APP"}, ["apple"]),
        ({"q": "бежа"}, ["run"]),
        ({"q": "  run  "}, ["run"]),
        ({"q": "missing"}, []),
        ({"status": StudyStatus.LEARNED}, ["run"]),
        ({"level": LanguageLevel.A1}, ["apple"]),
        ({"part_of_speech": PartOfSpeech.VERB}, ["run"]),
        ({"register": UsageRegister.FORMAL}, ["run"]),
        ({"topic": "food"}, ["apple"]),
        # A word with both selected topics is listed once
        ({"topic": ["food", "fruit"]}, ["apple"]),
        ({"q": "apple", "level": LanguageLevel.B2}, []),
        # Unknown values are ignored instead of emptying the table
        ({"status": "WRONG", "level": "Z9"}, ["apple", "run"]),
    ],
)
def test_search_and_filters(logged_in, dictionary, params, expected):
    response = logged_in.get(SEARCH_URL, params)

    assert response.status_code == 200
    assert found_words(response) == expected


def test_filters_are_kept_after_deleting_a_word(logged_in, user, dictionary):
    extra = Word.objects.create(user=user, english_name="tea", russian_name="чай")

    response = logged_in.post(
        reverse("dictionary:delete-selected-words"),
        {"selected_words": [extra.id], "q": "run"},
        headers={"HX-Request": "true"},
    )

    assert found_words(response) == ["run"]


@pytest.mark.django_db
def test_guest_cannot_search(client):
    response = client.get(SEARCH_URL)

    assert response.status_code == 302
    assert response.url.startswith(reverse("account_login"))
