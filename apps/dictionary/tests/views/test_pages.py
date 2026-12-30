import pytest
from django.urls import reverse

from apps.dictionary.models import Word

pytestmark = pytest.mark.django_db

DICTIONARY_URL = reverse("dictionary:dictionary-list")
NEW_WORD_URL = reverse("dictionary:new-dictionary-word")


@pytest.mark.parametrize("url", [DICTIONARY_URL, NEW_WORD_URL])
def test_page_opens_for_logged_in_user(logged_in, url):
    response = logged_in.get(url)

    assert response.status_code == 200


@pytest.mark.parametrize("url", [DICTIONARY_URL, NEW_WORD_URL])
def test_guest_is_redirected_to_login(client, url):
    response = client.get(url)

    assert response.status_code == 302
    assert response.url.startswith(reverse("account_login"))


def test_dictionary_shows_only_own_words(logged_in, word, django_user_model):
    other_user = django_user_model.objects.create_user(username="other_user")
    Word.objects.create(user=other_user, english_name="banana", russian_name="банан")

    response = logged_in.get(DICTIONARY_URL)

    assert list(response.context["words"]) == [word]
    assert "банан" not in response.content.decode()
