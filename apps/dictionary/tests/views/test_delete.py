from unittest.mock import MagicMock, patch

from django.contrib import messages
from django.contrib.messages import get_messages
from django.urls import reverse

from apps.dictionary.models import Word
from apps.progress.models import UserSRS
from redis_service import r

DELETE_WORDS_URL = reverse("dictionary:delete-selected-words")


def test_guest_cannot_delete_words(client, word):
    response = client.post(
        DELETE_WORDS_URL,
        {"selected_words": [word.id]},
        headers={"HX-Request": "true"},
    )

    assert response.status_code == 302
    assert response.url.startswith(reverse("account_login"))
    assert word in Word.objects.all()


def test_success_delete_words(logged_in, user):
    apple = Word.objects.create(user=user, english_name="apple", russian_name="яблоко")
    banana = Word.objects.create(user=user, english_name="banana", russian_name="банан")
    orange = Word.objects.create(
        user=user, english_name="orange", russian_name="апельсин"
    )

    response = logged_in.post(
        DELETE_WORDS_URL,
        {"selected_words": [banana.id, orange.id]},
        headers={"HX-Request": "true"},
    )
    assert response.status_code == 200

    words = Word.objects.all()
    assert apple in words
    assert banana not in words
    assert orange not in words

    assert r.get(f"{user.username}:{user.id}:del_counter") == "2"


@patch("apps.dictionary.views.AchievementChecker")
def test_deleting_words_checks_achievements(
    checker_class: MagicMock, logged_in, user, word
):
    logged_in.post(
        DELETE_WORDS_URL,
        {"selected_words": [word.id]},
        headers={"HX-Request": "true"},
    )

    checker_class.assert_called_once_with(user)
    checker_class.return_value.check_deleted_words.assert_called_once_with()


def test_deleting_word_removes_its_srs(logged_in, user, word):
    kept = Word.objects.create(user=user, english_name="banana", russian_name="банан")
    UserSRS.objects.create(user=user, word=word)
    kept_srs = UserSRS.objects.create(user=user, word=kept)

    logged_in.post(
        DELETE_WORDS_URL,
        {"selected_words": [word.id]},
        headers={"HX-Request": "true"},
    )

    assert list(UserSRS.objects.all()) == [kept_srs]


def test_other_users_word_is_not_deleted(logged_in, user, word, django_user_model):
    other_user = django_user_model.objects.create_user(username="other_user")
    foreign = Word.objects.create(
        user=other_user, english_name="banana", russian_name="банан"
    )

    logged_in.post(
        DELETE_WORDS_URL,
        {"selected_words": [word.id, foreign.id]},
        headers={"HX-Request": "true"},
    )

    assert list(Word.objects.all()) == [foreign]
    assert r.get(f"{user.username}:{user.id}:del_counter") == "1"


def test_request_without_htmx_deletes_nothing(logged_in, word):
    response = logged_in.post(DELETE_WORDS_URL, {"selected_words": [word.id]})

    assert response.status_code == 302
    assert response.url == reverse("dictionary:dictionary-list")
    assert word in Word.objects.all()


def test_empty_selection_deletes_nothing(logged_in, user, word):
    response = logged_in.post(DELETE_WORDS_URL, headers={"HX-Request": "true"})

    assert response.status_code == 200
    levels = [message.level for message in get_messages(response.wsgi_request)]
    assert messages.ERROR in levels
    assert word in Word.objects.all()
    assert r.get(f"{user.username}:{user.id}:del_counter") is None
