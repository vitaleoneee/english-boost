import pytest
from django.contrib import messages
from django.contrib.messages import get_messages
from django.urls import reverse

from apps.dictionary.choices import StudyStatus
from apps.dictionary.models import Word
from apps.progress.models import UserSRS

ADD_WORD_URL = reverse("dictionary:new-dictionary-word")
DICTIONARY_URL = reverse("dictionary:dictionary-list")


def test_new_word_is_saved_with_topics_and_srs(logged_in, user, topic, word_data):
    response = logged_in.post(ADD_WORD_URL, word_data)

    assert response.status_code == 302
    assert response.url == DICTIONARY_URL

    word = Word.objects.get()
    assert word.english_name == "pineapple"
    assert word.russian_name == "ананас"
    assert word.user == user
    assert list(word.topics.all()) == [topic]

    srs = UserSRS.objects.get()
    assert srs.word == word
    assert srs.user == user


@pytest.mark.django_db
def test_empty_form_saves_nothing(logged_in):
    response = logged_in.post(ADD_WORD_URL, {})

    assert response.status_code == 200
    errors = response.context["form"].errors
    assert "english_name" in errors
    assert "russian_name" in errors
    assert "status" in errors

    assert not Word.objects.exists()
    assert not UserSRS.objects.exists()


def test_learned_word_is_saved_without_srs(logged_in, word_data):
    word_data["status"] = StudyStatus.LEARNED

    response = logged_in.post(ADD_WORD_URL, word_data)

    assert response.status_code == 302
    assert Word.objects.get().status == StudyStatus.LEARNED
    assert not UserSRS.objects.exists()


def test_duplicate_word_is_rejected(logged_in, word_data):
    logged_in.post(ADD_WORD_URL, word_data)

    response = logged_in.post(ADD_WORD_URL, word_data)

    assert response.status_code == 200
    levels = [message.level for message in get_messages(response.wsgi_request)]
    assert messages.ERROR in levels

    assert Word.objects.count() == 1
    assert UserSRS.objects.count() == 1


def test_new_word_is_shown_in_dictionary_table(logged_in, word_data):
    logged_in.post(ADD_WORD_URL, word_data)

    response = logged_in.get(DICTIONARY_URL)

    assert response.status_code == 200
    assert [word.english_name for word in response.context["words"]] == ["pineapple"]
    assert "ананас" in response.content.decode()
