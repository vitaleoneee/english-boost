from unittest.mock import MagicMock, patch

import pytest
from django.db import IntegrityError

from apps.dictionary.models import Topic, Word

pytestmark = pytest.mark.django_db


@patch("apps.dictionary.models.gettext", return_value="Food")
def test_topic_display_name_without_translation(mock_gettext: MagicMock):
    topic = Topic(name="Food")
    assert topic.display_name == "Food"


@patch("apps.dictionary.models.gettext", return_value="Еда")
def test_topic_display_name_with_translation(mock_gettext: MagicMock):
    topic = Topic(name="Food")
    assert topic.display_name == "Еда (Food)"


def test_same_word_different_case_forbidden(user):
    Word.objects.create(user=user, english_name="Apple", russian_name="яблоко")
    with pytest.raises(IntegrityError):
        Word.objects.create(user=user, english_name="apple", russian_name="яблоко")


def test_duplicate_forbidden(word):
    with pytest.raises(IntegrityError):
        Word.objects.create(user=word.user, english_name="apple", russian_name="яблоко")


def test_same_word_other_translation_allowed(word):
    Word.objects.create(user=word.user, english_name="apple", russian_name="яблоня")


def test_same_word_other_user_allowed(word, django_user_model):
    other_user = django_user_model.objects.create_user(username="other_user")

    Word.objects.create(user=other_user, english_name="apple", russian_name="яблоко")


@patch("apps.progress.achievements.AchievementChecker")
def test_hook_on_create_word(checker_class: MagicMock, user):
    word = Word.objects.create(user=user, english_name="tea", russian_name="чай")
    word.russian_name = "чаёк"  # Hook will not be called when a field changes
    word.save()

    checker_class.assert_called_once_with(user)
    checker_class.return_value.check_word_count.assert_called_once_with()
